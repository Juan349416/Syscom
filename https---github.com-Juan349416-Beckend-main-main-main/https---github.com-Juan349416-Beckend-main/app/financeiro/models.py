# -*- coding: utf-8 -*-
"""
app/financeiro/models.py

As entidades Financeiro/FinanceiroParcela (RF009/RF010/RF011/RF014).
`Financeiro.gerar(...)` recebe uma FormaPagamento (do dominio
formas_pagamento) pronta e monta as parcelas certas - por isso este
dominio depende de formas_pagamento, e compras/vendas dependem deste
dominio para gerar a conta a pagar/receber.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional

from app.formas_pagamento.models import FormaPagamento

PAGAR = 0     # RNF-P010: conta gerada na compra
RECEBER = 1   # RNF-P010: conta gerada na venda
PENDENTE = 0
PAGA = 1


@dataclass
class FinanceiroParcela:
    n_parcela: int
    data_vencimento: date
    valor_original: float
    valor_final: float
    status: int = PENDENTE
    desconto: float = 0.0
    acrescimo: float = 0.0
    data_pagamento: Optional[date] = None
    id: Optional[int] = None
    financeiro_id: Optional[int] = None

    def dar_baixa(self, data_pagamento: date) -> None:
        """RF011."""
        self.status = PAGA
        self.data_pagamento = data_pagamento


@dataclass
class Financeiro:
    data_conta: date
    pagar_ou_receber: int
    forma_pagamento_id: int
    compra_id: Optional[int] = None
    venda_id: Optional[int] = None
    tipo_conta_id: Optional[int] = None
    parcelas: List[FinanceiroParcela] = field(default_factory=list)
    id: Optional[int] = None

    @staticmethod
    def gerar(data_conta: date, pagar_ou_receber: int, forma_pagamento: FormaPagamento,
              valor_total: float, compra_id: Optional[int] = None,
              venda_id: Optional[int] = None) -> "Financeiro":
        """Monta um Financeiro ja com as parcelas certas, de acordo com a
        forma de pagamento (RNF-P009/P010/P011)."""
        financeiro = Financeiro(
            data_conta=data_conta, pagar_ou_receber=pagar_ou_receber,
            forma_pagamento_id=forma_pagamento.id, compra_id=compra_id, venda_id=venda_id,
        )
        vencimentos = forma_pagamento.gerar_datas_vencimento(data_conta)
        quantidade = len(vencimentos)
        valor_parcela = round(valor_total / quantidade, 2)
        # A ultima parcela absorve a diferenca de arredondamento, para que a
        # soma das parcelas feche exatamente com o total (200/3 -> 66.67+66.67+66.66).
        valor_ultima = round(valor_total - valor_parcela * (quantidade - 1), 2)
        financeiro.parcelas = []
        for numero, vencimento in enumerate(vencimentos, start=1):
            valor = valor_ultima if numero == quantidade else valor_parcela
            financeiro.parcelas.append(FinanceiroParcela(
                n_parcela=numero, data_vencimento=vencimento,
                valor_original=valor, valor_final=valor,
            ))
        return financeiro
