"""PADRAO: Facade (GoF).

Problema que resolve
--------------------
O controller conhecia SETE services (AuthService, CompraService,
VendaService, FinanceiroService, RelatorioService, CadastroService e
ProdutoCadastroService) e tinha uma funcao `get_*_service` para cada um.
Quem consome o modulo precisava saber QUAL service tem qual caso de uso.

Solucao
-------
`ComercialFacade` e' a porta de entrada UNICA do modulo comercial. Ela:

- recebe a Unit of Work e a Fabrica de repositorios (montadas pelo Depends);
- cria os services sob demanda (lazy), todos sobre a MESMA transacao;
- expoe um metodo por caso de uso, com nome de negocio.

O controller passa a depender de UM objeto. Os services continuam existindo
(Service Layer) -- a fachada nao tem regra de negocio, so' delega. Se amanha
`registrar_venda` mudar de service, o controller nao percebe.

    controller  ->  ComercialFacade  ->  Services  ->  Repositorios / UoW
"""
from __future__ import annotations

from datetime import date
from typing import List, Optional, Type

from app.comercial.fabricas import FabricaDeRepositorios
from app.comercial.models import Compra, Financeiro, FinanceiroParcela, ItemCompra, ItemVenda, Usuario, Venda
from app.comercial.repository import RepositorioBase
from app.comercial.service import (
    AuthService, CadastroService, CompraService, FinanceiroService, ProdutoCadastroService,
    RelatorioService, VendaService,
)
from app.unit_of_work import UnidadeDeTrabalho


class ComercialFacade:
    def __init__(self, uow: UnidadeDeTrabalho, fabrica: FabricaDeRepositorios) -> None:
        self._uow = uow
        self._fabrica = fabrica
        # Cache dos subsistemas: cada service e' criado so' quando usado.
        self._auth: Optional[AuthService] = None
        self._compras: Optional[CompraService] = None
        self._vendas: Optional[VendaService] = None
        self._financeiro: Optional[FinanceiroService] = None
        self._relatorios: Optional[RelatorioService] = None

    # ---- subsistemas (privados: o controller nao precisa conhece-los) ----
    @property
    def _servico_auth(self) -> AuthService:
        if self._auth is None:
            self._auth = AuthService(self._uow, self._fabrica)
        return self._auth

    @property
    def _servico_compras(self) -> CompraService:
        if self._compras is None:
            self._compras = CompraService(self._uow, self._fabrica)
        return self._compras

    @property
    def _servico_vendas(self) -> VendaService:
        if self._vendas is None:
            self._vendas = VendaService(self._uow, self._fabrica)
        return self._vendas

    @property
    def _servico_financeiro(self) -> FinanceiroService:
        if self._financeiro is None:
            self._financeiro = FinanceiroService(self._uow, self._fabrica)
        return self._financeiro

    @property
    def _servico_relatorios(self) -> RelatorioService:
        if self._relatorios is None:
            self._relatorios = RelatorioService(self._uow, self._fabrica)
        return self._relatorios

    # ---- autenticacao (RF015 / RNF-S001) ----
    def garantir_admin_inicial(self) -> None:
        self._servico_auth.garantir_admin_inicial()

    def login(self, login: str, senha: str) -> str:
        return self._servico_auth.login(login, senha)

    def cadastrar_usuario(self, nome: str, login: str, senha: str, perfil: str) -> Usuario:
        return self._servico_auth.cadastrar_usuario(nome, login, senha, perfil)

    @staticmethod
    def usuario_do_token(token: str) -> Optional[Usuario]:
        return AuthService.usuario_do_token(token)

    # ---- cadastros simples (RF001-RF005) ----
    def cadastro(self, tipo_repositorio: Type[RepositorioBase],
                 classe_service: Type[CadastroService] = CadastroService) -> CadastroService:
        """Devolve o service de cadastro do tipo pedido (Categoria, Cliente...)."""
        if classe_service is ProdutoCadastroService:
            return ProdutoCadastroService(self._uow, self._fabrica)
        return classe_service(self._uow, self._fabrica, tipo_repositorio)

    # ---- casos de uso ----
    def registrar_compra(self, fornecedor_id: int, itens: List[ItemCompra],
                         forma_pagamento_id: int, data_compra: Optional[date] = None) -> Compra:
        """RF007 / RF009."""
        return self._servico_compras.registrar_compra(
            fornecedor_id, itens, forma_pagamento_id, data_compra)

    def registrar_venda(self, cliente_id: int, itens: List[ItemVenda],
                        forma_pagamento_id: int, data_venda: Optional[date] = None) -> Venda:
        """RF006 / RF010."""
        return self._servico_vendas.registrar_venda(
            cliente_id, itens, forma_pagamento_id, data_venda)

    def dar_baixa_em_parcela(self, id_parcela: int,
                             data_pagamento: Optional[date] = None) -> FinanceiroParcela:
        """RF011."""
        return self._servico_financeiro.dar_baixa_em_parcela(id_parcela, data_pagamento)

    def relatorio_contas(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
                         pagar_ou_receber: Optional[int] = None) -> List[Financeiro]:
        """RF014."""
        return self._servico_financeiro.relatorio_contas(data_inicio, data_fim, pagar_ou_receber)

    def relatorio_vendas(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
                         cliente_id: Optional[int] = None) -> List[Venda]:
        """RF012."""
        return self._servico_relatorios.relatorio_vendas(data_inicio, data_fim, cliente_id)

    def relatorio_compras(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
                          fornecedor_id: Optional[int] = None) -> List[Compra]:
        """RF013."""
        return self._servico_relatorios.relatorio_compras(data_inicio, data_fim, fornecedor_id)
