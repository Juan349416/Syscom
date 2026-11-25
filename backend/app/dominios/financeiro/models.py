# -*- coding: utf-8 -*-
"""
app/dominios/financeiro/models.py

As entidades Financeiro/FinanceiroParcela (RF009/RF010/RF011/RF014).
Quem MONTA um Financeiro com suas parcelas nao e' esta classe: e' o
Factory Method `CriadorDeConta` (criacionais/factory_method/criador_de_conta.py)
junto da Strategy de parcelamento. A entidade guarda so' o que diz respeito a ela.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional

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

    def esta_paga(self) -> bool:
        return self.status == PAGA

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

    @property
    def valor_total(self) -> float:
        return round(sum(parcela.valor_original for parcela in self.parcelas), 2)
