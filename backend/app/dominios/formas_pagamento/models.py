# -*- coding: utf-8 -*-
"""
app/dominios/formas_pagamento/models.py

A entidade FormaPagamento - quem manda no numero de parcelas e no
prazo entre elas de qualquer compra/venda (RNF-P011). O calculo das
parcelas em si mora nas estrategias (comportamentais/strategy/parcelamento.py).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class FormaPagamento:
    nome: str
    qtde_parcela: int
    prazo: int             # dias entre uma parcela e a proxima
    avista_aprazo: int     # 0 = a vista, 1 = a prazo
    id: Optional[int] = None

    def e_a_vista(self) -> bool:
        return self.avista_aprazo == 0
