# -*- coding: utf-8 -*-
"""app/formas_pagamento/schemas.py — entrada e saida do dominio FormaPagamento."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class FormaPagamentoEntrada(BaseModel):
    nome: str
    qtde_parcela: int = Field(ge=1)
    prazo: int = Field(ge=0, description="dias entre uma parcela e a proxima")
    avista_aprazo: int = Field(ge=0, le=1, description="0=a vista, 1=a prazo")


class FormaPagamentoSaida(FormaPagamentoEntrada):
    model_config = ConfigDict(from_attributes=True)
    id: int
