# -*- coding: utf-8 -*-
"""app/financeiro/schemas.py — entrada e saida do dominio Financeiro."""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class ParcelaSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    n_parcela: int
    data_vencimento: date
    data_pagamento: Optional[date]
    valor_original: float
    valor_final: float
    status: int


class FinanceiroSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    data_conta: date
    pagar_ou_receber: int
    compra_id: Optional[int]
    venda_id: Optional[int]
    parcelas: List[ParcelaSaida]


class BaixaEntrada(BaseModel):
    data_pagamento: Optional[date] = None
