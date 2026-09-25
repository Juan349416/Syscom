"""PADROES: Service Layer (Fowler) + Template Method + Facade.

- Service Layer: um metodo por caso de uso. E' o unico lugar que ORQUESTRA
  varios objetos e abre/fecha a transacao (via Unit of Work).
- Template Method: `CadastroService.criar()` fixa o roteiro (validar ->
  gravar -> avisar) e deixa ganchos vazios que as filhas preenchem. Veja
  `ProdutoCadastroService`, que so' reescreve a validacao (RF005).
- Facade: os Services sao a fachada do modulo comercial. O controller fala
  com eles e nunca com repositorio, builder, corrente ou estrategia.
"""
from __future__ import annotations

import secrets
from datetime import date
from typing import List, Optional, Type

from app.comercial.builders import FinanceiroBuilder
from app.comercial.erros import (
    CredenciaisInvalidasError, NaoEncontradoError, RegraDeNegocioError,
)
from app.comercial.estrategias import EstrategiaDeSenha, HashSha256
from app.comercial.fabricas import FabricaDeRepositorios
from app.comercial.models import Compra, Financeiro, FinanceiroParcela, ItemCompra, ItemVenda, Usuario, Venda
from app.comercial.repository import ProdutoRepositorio, RepositorioBase
from app.comercial.validacoes import ContextoDeVenda, montar_corrente_de_venda
from app.config import Configuracao
from app.eventos import (
    COMPRA_REGISTRADA, PARCELA_BAIXADA, USUARIO_LOGADO, VENDA_REGISTRADA, Evento, PublicadorDeEventos,
)
from app.unit_of_work import UnidadeDeTrabalho


class ServiceBase:
    """O que todo Service precisa: a transacao, a fabrica e o publicador."""

    def __init__(self, uow: UnidadeDeTrabalho, fabrica: FabricaDeRepositorios) -> None:
        self.uow = uow
        self.fabrica = fabrica
        self.publicador = PublicadorDeEventos()

    def _anunciar(self, nome: str, **dados) -> None:
        self.publicador.publicar(Evento(nome=nome, dados=dados))


# ---------------------------------------------------------------------------
# RF001-RF005: cadastros simples
# ---------------------------------------------------------------------------
class CadastroService(ServiceBase):
    """TEMPLATE METHOD.

    `criar`, `buscar`, `listar` e `excluir` sao iguais para Categoria,
    Cliente, Fornecedor, FormaPagamento e TipoConta. Quem precisa de uma
    regra a mais herda e reescreve so' o gancho.
    """

    def __init__(self, uow, fabrica, tipo_repositorio: Type[RepositorioBase]) -> None:
        super().__init__(uow, fabrica)
        self.tipo_repositorio = tipo_repositorio

    @property
    def repositorio(self) -> RepositorioBase:
        return self.fabrica.criar(self.tipo_repositorio)

    # ---- o template: o roteiro fixo ----
    def criar(self, entidade):
        self.validar_antes_de_criar(entidade)   # gancho 1
        with self.uow:
            self.repositorio.adicionar(entidade)
        self.depois_de_criar(entidade)          # gancho 2
        return entidade

    def buscar(self, id_: int):
        entidade = self.repositorio.buscar_por_id(id_)
        if entidade is None:
            raise NaoEncontradoError(f"Registro id={id_} nao encontrado.")
        return entidade

    def listar(self):
        return self.repositorio.listar_todos()

    def excluir(self, id_: int) -> None:
        with self.uow:
            self.repositorio.excluir(id_)

    # ---- os ganchos: vazios aqui, preenchidos por quem precisar ----
    def validar_antes_de_criar(self, entidade) -> None:
        return None

    def depois_de_criar(self, entidade) -> None:
        return None


class ProdutoCadastroService(CadastroService):
    """RF005: produto so' existe com categoria valida. Nenhuma outra linha
    do CadastroService precisou ser reescrita."""

    def __init__(self, uow, fabrica) -> None:
        super().__init__(uow, fabrica, ProdutoRepositorio)

    def validar_antes_de_criar(self, entidade) -> None:
        if not entidade.categoria_id:
            raise RegraDeNegocioError("Produto precisa de uma categoria (RF005).")
        if self.fabrica.categorias().buscar_por_id(entidade.categoria_id) is None:
            raise NaoEncontradoError(
                f"Categoria id={entidade.categoria_id} nao encontrada."
            )


# ---------------------------------------------------------------------------
# RF007 / RF009: compra
# ---------------------------------------------------------------------------
class CompraService(ServiceBase):
    def registrar_compra(self, fornecedor_id: int, itens: List[ItemCompra],
                         forma_pagamento_id: int, data_compra: Optional[date] = None) -> Compra:
        data_compra = data_compra or date.today()

        if self.fabrica.fornecedores().buscar_por_id(fornecedor_id) is None:
            raise NaoEncontradoError("Fornecedor nao encontrado.")

        forma = self.fabrica.formas_pagamento().buscar_por_id(forma_pagamento_id)
        if forma is None:
            raise NaoEncontradoError("Forma de pagamento nao encontrada.")

        produtos_repo = self.fabrica.produtos()
        produtos_afetados = []
        for item in itens:
            produto = produtos_repo.buscar_por_id(item.produto_id)
            if produto is None:
                raise NaoEncontradoError(f"Produto id={item.produto_id} nao encontrado.")
            produtos_afetados.append(produto)

        # Tudo o que vem daqui para baixo e' uma transacao so' (Unit of Work).
        with self.uow:
            compra = Compra(fornecedor_id=fornecedor_id, data_compra=data_compra, itens=itens)
            self.fabrica.compras().adicionar(compra)

            for item, produto in zip(itens, produtos_afetados):
                # RNF-P002/P006/P007: a propria entidade sabe reagir a compra.
                produto.registrar_compra(item.quantidade, item.valor_unitario)

            # RF009: Builder + Strategy montam a conta A PAGAR com as parcelas.
            financeiro = (FinanceiroBuilder()
                          .na_data(data_compra)
                          .a_pagar()
                          .com_forma_de_pagamento(forma)
                          .no_valor(compra.valor_total)
                          .originado_da_compra(compra.id)
                          .construir())
            self.fabrica.financeiros().adicionar(financeiro)

        self._anunciar(COMPRA_REGISTRADA, compra_id=compra.id, valor=compra.valor_total,
                       produtos_afetados=produtos_afetados)
        return compra


# ---------------------------------------------------------------------------
# RF006 / RF010: venda
# ---------------------------------------------------------------------------
class VendaService(ServiceBase):
    def registrar_venda(self, cliente_id: int, itens: List[ItemVenda],
                        forma_pagamento_id: int, data_venda: Optional[date] = None) -> Venda:
        data_venda = data_venda or date.today()

        # CHAIN OF RESPONSIBILITY: nenhuma regra escrita aqui dentro.
        contexto = ContextoDeVenda(
            cliente_id=cliente_id, itens=itens, forma_pagamento_id=forma_pagamento_id,
            data_venda=data_venda, fabrica=self.fabrica,
        )
        montar_corrente_de_venda().validar(contexto)

        with self.uow:
            venda = Venda(cliente_id=cliente_id, data_venda=data_venda, itens=itens)
            self.fabrica.vendas().adicionar(venda)

            for item in itens:
                # RNF-P001 / RNF-P005
                contexto.produtos[item.produto_id].registrar_venda(
                    item.quantidade, item.valor_unitario
                )

            # RF010: conta A RECEBER.
            financeiro = (FinanceiroBuilder()
                          .na_data(data_venda)
                          .a_receber()
                          .com_forma_de_pagamento(contexto.forma_pagamento)
                          .no_valor(venda.valor_total)
                          .originado_da_venda(venda.id)
                          .construir())
            self.fabrica.financeiros().adicionar(financeiro)

        # OBSERVER: quem quiser logar, alertar estoque baixo ou avisar alguem
        # se inscreve neste evento -- o service nao precisa saber quem sao.
        self._anunciar(VENDA_REGISTRADA, venda_id=venda.id, valor=venda.valor_total,
                       cliente_id=cliente_id,
                       produtos_afetados=list(contexto.produtos.values()))
        return venda


# ---------------------------------------------------------------------------
# RF011 / RF014: financeiro
# ---------------------------------------------------------------------------
class FinanceiroService(ServiceBase):
    def dar_baixa_em_parcela(self, id_parcela: int,
                             data_pagamento: Optional[date] = None) -> FinanceiroParcela:
        data_pagamento = data_pagamento or date.today()
        parcela = self.fabrica.parcelas().buscar_por_id(id_parcela)
        if parcela is None:
            raise NaoEncontradoError("Parcela nao encontrada.")
        if parcela.esta_paga():
            raise RegraDeNegocioError(f"A parcela {id_parcela} ja esta baixada.")

        with self.uow:
            parcela.dar_baixa(data_pagamento)  # regra dentro da propria entidade

        self._anunciar(PARCELA_BAIXADA, parcela_id=parcela.id, valor=parcela.valor_final)
        return parcela

    def relatorio_contas(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
                         pagar_ou_receber: Optional[int] = None) -> List[Financeiro]:
        return self.fabrica.financeiros().listar(data_inicio, data_fim, pagar_ou_receber)


# ---------------------------------------------------------------------------
# RF012 / RF013: relatorios
# ---------------------------------------------------------------------------
class RelatorioService(ServiceBase):
    def relatorio_vendas(self, data_inicio=None, data_fim=None, cliente_id=None) -> List[Venda]:
        return self.fabrica.vendas().listar(data_inicio, data_fim, cliente_id)

    def relatorio_compras(self, data_inicio=None, data_fim=None, fornecedor_id=None) -> List[Compra]:
        return self.fabrica.compras().listar(data_inicio, data_fim, fornecedor_id)


# ---------------------------------------------------------------------------
# RF015 / RNF-S001: autenticacao
# ---------------------------------------------------------------------------
class GerenciadorDeTokens:
    """Singleton: os tokens emitidos precisam ser os mesmos para a aplicacao
    inteira. (Em producao isto viraria JWT assinado ou Redis; a interface
    do AuthService nao mudaria.)"""

    _instancia: "GerenciadorDeTokens | None" = None

    def __new__(cls) -> "GerenciadorDeTokens":
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._tokens = {}
        return cls._instancia

    def emitir(self, usuario: Usuario) -> str:
        token = secrets.token_hex(16)
        self._tokens[token] = usuario
        return token

    def dono_do_token(self, token: str) -> Optional[Usuario]:
        return self._tokens.get(token)

    def revogar(self, token: str) -> None:
        self._tokens.pop(token, None)


class AuthService(ServiceBase):
    def __init__(self, uow, fabrica, estrategia_de_senha: Optional[EstrategiaDeSenha] = None) -> None:
        super().__init__(uow, fabrica)
        # STRATEGY injetada: trocar SHA-256 por bcrypt e' trocar este objeto.
        self.senhas = estrategia_de_senha or HashSha256()
        self.tokens = GerenciadorDeTokens()

    def garantir_admin_inicial(self) -> None:
        usuarios = self.fabrica.usuarios()
        if usuarios.existe_algum():
            return
        config = Configuracao()
        with self.uow:
            usuarios.adicionar(Usuario(
                nome="Administrador", login=config.admin_login,
                senha_hash=self.senhas.gerar_hash(config.admin_senha), perfil="ADMIN",
            ))

    def cadastrar_usuario(self, nome: str, login: str, senha: str, perfil: str) -> Usuario:
        usuarios = self.fabrica.usuarios()
        if usuarios.buscar_por_login(login) is not None:
            raise RegraDeNegocioError(f"Ja existe um usuario com o login '{login}'.")
        usuario = Usuario(nome=nome, login=login,
                          senha_hash=self.senhas.gerar_hash(senha), perfil=perfil)
        with self.uow:
            usuarios.adicionar(usuario)
        return usuario

    def login(self, login: str, senha: str) -> str:
        usuario = self.fabrica.usuarios().buscar_por_login(login)
        if usuario is None or not self.senhas.conferir(senha, usuario.senha_hash):
            # A mensagem nao diz QUAL dos dois errou, de proposito.
            raise CredenciaisInvalidasError("Login ou senha invalidos.")
        token = self.tokens.emitir(usuario)
        self._anunciar(USUARIO_LOGADO, login=usuario.login, perfil=usuario.perfil)
        return token

    @staticmethod
    def usuario_do_token(token: str) -> Optional[Usuario]:
        return GerenciadorDeTokens().dono_do_token(token)
