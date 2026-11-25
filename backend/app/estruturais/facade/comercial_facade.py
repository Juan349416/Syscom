"""PADRAO ESTRUTURAL: Facade (GoF) - a porta de entrada unica do modulo comercial.

Problema
--------
Os controllers de auth, compras, vendas, financeiro e relatorios precisavam
conhecer cinco services, o construtor de cada um e as dependencias de cada
um (cinco repositorios soltos!). Quem consome o modulo tinha que saber QUAL
service tem qual caso de uso.

Solucao
-------
`ComercialFacade` recebe a Unit of Work, a Fabrica de repositorios e o
Publicador (montados pela injecao de dependencias) e:

- cria os services sob demanda (lazy), TODOS sobre a mesma transacao;
- expoe um metodo por caso de uso, com nome de negocio.

A fachada NAO tem regra de negocio: so' delega. Os Services continuam
existindo (Service Layer). Se amanha `registrar_venda` mudar de service,
o controller nao percebe.

    controller  ->  ComercialFacade  ->  Services  ->  Repositorios / UoW
"""
from __future__ import annotations

from datetime import date
from typing import Any, Dict, List, Optional, Tuple, Type, TypeVar

from app.arquitetura.service_layer.service_base import ServiceBase
from app.arquitetura.unit_of_work.unidade_de_trabalho import UnidadeDeTrabalho
from app.comportamentais.observer.eventos import PublicadorDeEventos
from app.comportamentais.strategy.senha import EstrategiaDeSenha
from app.criacionais.factory_method.fabrica_de_repositorios import FabricaDeRepositorios
from app.dominios.auth.models import Usuario
from app.dominios.auth.service import AuthService
from app.dominios.compras.models import Compra, ItemCompra
from app.dominios.compras.service import CompraService
from app.dominios.financeiro.models import Financeiro, FinanceiroParcela
from app.dominios.financeiro.service import FinanceiroService
from app.dominios.relatorios.service import RelatorioService
from app.dominios.vendas.models import ItemVenda, Venda
from app.dominios.vendas.service import VendaService

S = TypeVar("S", bound=ServiceBase)


class ComercialFacade:
    def __init__(self, uow: UnidadeDeTrabalho, fabrica: FabricaDeRepositorios,
                 publicador: Optional[PublicadorDeEventos] = None,
                 estrategia_de_senha: Optional[EstrategiaDeSenha] = None) -> None:
        self._uow = uow
        self._fabrica = fabrica
        self._publicador = publicador or PublicadorDeEventos()
        self._estrategia_de_senha = estrategia_de_senha
        self._servicos: Dict[type, ServiceBase] = {}  # cada service nasce so' quando usado

    def _servico(self, classe: Type[S]) -> S:
        if classe not in self._servicos:
            if classe is AuthService:
                self._servicos[classe] = AuthService(
                    self._uow, self._fabrica, self._publicador, self._estrategia_de_senha)
            else:
                self._servicos[classe] = classe(self._uow, self._fabrica, self._publicador)
        return self._servicos[classe]  # type: ignore[return-value]

    # ---- autenticacao (RF015 / RNF-S001) ----
    def garantir_admin_inicial(self) -> None:
        self._servico(AuthService).garantir_admin_inicial()

    def login(self, login: str, senha: str) -> str:
        return self._servico(AuthService).login(login, senha)

    def cadastrar_usuario(self, nome: str, login: str, senha: str, perfil: str) -> Usuario:
        return self._servico(AuthService).cadastrar_usuario(nome, login, senha, perfil)

    def listar_usuarios(self) -> List[Usuario]:
        return self._servico(AuthService).listar_usuarios()

    # ---- compras e vendas (RF006 / RF007 / RF009 / RF010) ----
    def registrar_compra(self, fornecedor_id: int, itens: List[ItemCompra],
                         forma_pagamento_id: int, data_compra: Optional[date] = None) -> Compra:
        return self._servico(CompraService).registrar_compra(
            fornecedor_id, itens, forma_pagamento_id, data_compra)

    def registrar_venda(self, cliente_id: int, itens: List[ItemVenda],
                        forma_pagamento_id: int, data_venda: Optional[date] = None) -> Venda:
        return self._servico(VendaService).registrar_venda(
            cliente_id, itens, forma_pagamento_id, data_venda)

    # ---- financeiro (RF011 / RF014) ----
    def dar_baixa_em_parcela(self, id_parcela: int,
                             data_pagamento: Optional[date] = None) -> FinanceiroParcela:
        return self._servico(FinanceiroService).dar_baixa_em_parcela(id_parcela, data_pagamento)

    def relatorio_contas(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
                         pagar_ou_receber: Optional[int] = None) -> List[Financeiro]:
        return self._servico(FinanceiroService).relatorio_contas(data_inicio, data_fim, pagar_ou_receber)

    # ---- relatorios (RF012 / RF013 + consolidado + exportacao) ----
    def relatorio_vendas(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
                         cliente_id: Optional[int] = None) -> List[Venda]:
        return self._servico(RelatorioService).relatorio_vendas(data_inicio, data_fim, cliente_id)

    def relatorio_compras(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
                          fornecedor_id: Optional[int] = None) -> List[Compra]:
        return self._servico(RelatorioService).relatorio_compras(data_inicio, data_fim, fornecedor_id)

    def relatorio_consolidado(self, data_inicio: Optional[date] = None,
                              data_fim: Optional[date] = None) -> Dict[str, Any]:
        return self._servico(RelatorioService).relatorio_consolidado(data_inicio, data_fim)

    def exportar_relatorio(self, nome: str, formato: str, data_inicio: Optional[date] = None,
                           data_fim: Optional[date] = None) -> Tuple[bytes, str, str]:
        return self._servico(RelatorioService).exportar(nome, formato, data_inicio, data_fim)
