"""PADRAO: Builder (GoF).

Montar um `Financeiro` exige varios passos: saber se e' conta a pagar ou a
receber, de qual compra/venda veio, qual a forma de pagamento, e so' entao
calcular as parcelas. Um construtor com sete parametros posicionais e' facil
de errar (`Financeiro(data, 0, 3, None, 12, ...)` -- qual e' qual?).

O Builder deixa a montagem legivel e permite validar no fim:

    financeiro = (FinanceiroBuilder()
                  .na_data(hoje)
                  .a_receber()
                  .com_forma_de_pagamento(forma)
                  .no_valor(venda.valor_total)
                  .originado_da_venda(venda.id)
                  .construir())
"""
from __future__ import annotations

from datetime import date
from typing import Optional

from app.comercial.erros import RegraDeNegocioError
from app.comercial.estrategias import EstrategiaDeParcelamento, SeletorDeParcelamento
from app.comercial.models import PAGAR, RECEBER, Financeiro, FormaPagamento


class FinanceiroBuilder:
    def __init__(self, estrategia: Optional[EstrategiaDeParcelamento] = None) -> None:
        self._data: Optional[date] = None
        self._tipo: Optional[int] = None
        self._forma: Optional[FormaPagamento] = None
        self._valor_total: float = 0.0
        self._compra_id: Optional[int] = None
        self._venda_id: Optional[int] = None
        self._tipo_conta_id: Optional[int] = None
        self._estrategia = estrategia  # None = deixa o seletor decidir

    # cada passo devolve `self`, e' o que permite encadear as chamadas
    def na_data(self, data_conta: date) -> "FinanceiroBuilder":
        self._data = data_conta
        return self

    def a_pagar(self) -> "FinanceiroBuilder":
        self._tipo = PAGAR
        return self

    def a_receber(self) -> "FinanceiroBuilder":
        self._tipo = RECEBER
        return self

    def com_forma_de_pagamento(self, forma: FormaPagamento) -> "FinanceiroBuilder":
        self._forma = forma
        return self

    def no_valor(self, valor_total: float) -> "FinanceiroBuilder":
        self._valor_total = valor_total
        return self

    def originado_da_compra(self, compra_id: Optional[int]) -> "FinanceiroBuilder":
        self._compra_id = compra_id
        return self

    def originado_da_venda(self, venda_id: Optional[int]) -> "FinanceiroBuilder":
        self._venda_id = venda_id
        return self

    def do_tipo_de_conta(self, tipo_conta_id: Optional[int]) -> "FinanceiroBuilder":
        self._tipo_conta_id = tipo_conta_id
        return self

    def com_estrategia(self, estrategia: EstrategiaDeParcelamento) -> "FinanceiroBuilder":
        """Permite forcar uma politica de parcelamento (util em teste)."""
        self._estrategia = estrategia
        return self

    def construir(self) -> Financeiro:
        if self._data is None or self._tipo is None or self._forma is None:
            raise RegraDeNegocioError(
                "Financeiro incompleto: faltou data, tipo (pagar/receber) ou forma de pagamento."
            )
        if self._valor_total <= 0:
            raise RegraDeNegocioError("Financeiro precisa de um valor maior que zero.")

        financeiro = Financeiro(
            data_conta=self._data,
            pagar_ou_receber=self._tipo,
            forma_pagamento_id=self._forma.id,
            compra_id=self._compra_id,
            venda_id=self._venda_id,
            tipo_conta_id=self._tipo_conta_id,
        )
        estrategia = self._estrategia or SeletorDeParcelamento.escolher(self._forma)
        financeiro.parcelas = estrategia.gerar_parcelas(self._data, self._valor_total, self._forma)
        return financeiro
