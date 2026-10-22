# -*- coding: utf-8 -*-
"""
app/formas_pagamento/models.py

A entidade FormaPagamento - quem manda no numero de parcelas e no
prazo entre elas de qualquer compra/venda (RNF-P011).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import List, Optional


@dataclass
class FormaPagamento:
    nome: str
    qtde_parcela: int
    prazo: int             # dias entre uma parcela e a proxima
    avista_aprazo: int     # 0 = a vista, 1 = a prazo
    id: Optional[int] = None

    def gerar_datas_vencimento(self, data_base: date) -> List[date]:
        """RNF-P011: quem manda no numero de parcelas e no prazo entre elas
        e a forma de pagamento escolhida."""
        qtde = max(self.qtde_parcela, 1)
        return [data_base + timedelta(days=self.prazo * numero) for numero in range(1, qtde + 1)]
