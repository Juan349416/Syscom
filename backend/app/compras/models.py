# -*- coding: utf-8 -*-
"""app/compras/models.py — as entidades Compra e ItemCompra (RF007/RF009)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional


@dataclass
class ItemCompra:
    produto_id: int
    quantidade: int
    valor_unitario: float
    id: Optional[int] = None

    @property
    def subtotal(self) -> float:
        return self.quantidade * self.valor_unitario


@dataclass
class Compra:
    fornecedor_id: int
    data_compra: date
    itens: List[ItemCompra] = field(default_factory=list)
    id: Optional[int] = None

    @property
    def valor_total(self) -> float:
        return round(sum(item.subtotal for item in self.itens), 2)
