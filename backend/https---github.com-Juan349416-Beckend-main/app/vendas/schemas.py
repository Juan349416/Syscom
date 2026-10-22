# -*- coding: utf-8 -*-
"""app/vendas/schemas.py — entrada e saida do dominio Venda."""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ItemVendaEntrada(BaseModel):
    produto_id: int
    quantidade: int = Field(gt=0)
    valor_unitario: float = Field(gt=0)


class ItemVendaSaida(ItemVendaEntrada):
    model_config = ConfigDict(from_attributes=True)
    id: int


class VendaEntrada(BaseModel):
    cliente_id: int
    forma_pagamento_id: int
    data_venda: Optional[date] = None
    itens: List[ItemVendaEntrada]


class VendaSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    cliente_id: int
    data_venda: date
    itens: List[ItemVendaSaida]
    valor_total: float
