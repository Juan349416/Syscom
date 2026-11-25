"""PADRAO CRIACIONAL: Factory Method (GoF) - quem sabe criar uma conta.

Toda compra gera uma conta A PAGAR e toda venda gera uma conta A RECEBER
(RNF-P010). O roteiro de montar uma conta e' o mesmo - validar o valor,
criar o `Financeiro`, pedir as parcelas a Strategy certa - mas O QUE e'
criado muda: uma aponta para `compra_id`, a outra para `venda_id`.

    CriadorDeConta                 <- Creator
        criar(...)                 <- roteiro fixo (usa o factory method)
        _novo_financeiro(...)      <- FACTORY METHOD (abstrato)
    CriadorDeContaAPagar           <- ConcreteCreator da compra
    CriadorDeContaAReceber         <- ConcreteCreator da venda

O service de compras so' conhece `CriadorDeContaAPagar`; o de vendas so'
`CriadorDeContaAReceber`. Uma conta nova (ex.: devolucao) e' uma subclasse.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date
from typing import Callable, Optional

from app.comportamentais.strategy.parcelamento import (
    EstrategiaDeParcelamento, escolher_estrategia_de_parcelamento,
)
from app.dominios.financeiro.models import PAGAR, RECEBER, Financeiro
from app.dominios.formas_pagamento.models import FormaPagamento
from app.nucleo.erros import RegraDeNegocioError

SeletorDeEstrategia = Callable[[FormaPagamento], EstrategiaDeParcelamento]


class CriadorDeConta(ABC):
    def __init__(self, seletor: Optional[SeletorDeEstrategia] = None) -> None:
        # a Strategy de parcelamento tambem e' injetavel (util em teste)
        self._seletor = seletor or escolher_estrategia_de_parcelamento

    def criar(self, data_conta: date, forma: FormaPagamento, valor_total: float,
              origem_id: Optional[int]) -> Financeiro:
        if valor_total <= 0:
            raise RegraDeNegocioError("Financeiro precisa de um valor maior que zero.")
        financeiro = self._novo_financeiro(data_conta, forma, origem_id)      # FACTORY METHOD
        estrategia = self._seletor(forma)                                     # STRATEGY
        financeiro.parcelas = estrategia.gerar_parcelas(data_conta, valor_total, forma)
        return financeiro

    @abstractmethod
    def _novo_financeiro(self, data_conta: date, forma: FormaPagamento,
                         origem_id: Optional[int]) -> Financeiro:
        ...


class CriadorDeContaAPagar(CriadorDeConta):
    """RF009: conta gerada por uma COMPRA."""

    def _novo_financeiro(self, data_conta, forma, origem_id):
        return Financeiro(data_conta=data_conta, pagar_ou_receber=PAGAR,
                          forma_pagamento_id=forma.id, compra_id=origem_id)


class CriadorDeContaAReceber(CriadorDeConta):
    """RF010: conta gerada por uma VENDA."""

    def _novo_financeiro(self, data_conta, forma, origem_id):
        return Financeiro(data_conta=data_conta, pagar_ou_receber=RECEBER,
                          forma_pagamento_id=forma.id, venda_id=origem_id)
