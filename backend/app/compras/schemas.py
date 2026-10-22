# -*- coding: utf-8 -*-
"""app/compras/schemas.py — entrada e saida do dominio Compra."""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ItemCompraEntrada(BaseModel):
    produto_id: int
    quantidade: int = Field(gt=0)
    valor_unitario: float = Field(gt=0)


class ItemCompraSaida(ItemCompraEntrada):
    model_config = ConfigDict(from_attributes=True)
    id: int


class CompraEntrada(BaseModel):
    fornecedor_id: int
    forma_pagamento_id: int
    data_compra: Optional[date] = None
    itens: List[ItemCompraEntrada]


class CompraSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    fornecedor_id: int
    data_compra: date
    itens: List[ItemCompraSaida]
    valor_total: float
