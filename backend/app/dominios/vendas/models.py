# -*- coding: utf-8 -*-
"""app/vendas/models.py — as entidades Venda e ItemVenda (RF006/RF010)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional


@dataclass
class ItemVenda:
    produto_id: int
    quantidade: int
    valor_unitario: float
    id: Optional[int] = None

    @property
    def subtotal(self) -> float:
        return self.quantidade * self.valor_unitario


@dataclass
class Venda:
    cliente_id: int
    data_venda: date
    itens: List[ItemVenda] = field(default_factory=list)
    id: Optional[int] = None

    @property
    def valor_total(self) -> float:
        return round(sum(item.subtotal for item in self.itens), 2)
