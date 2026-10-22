# -*- coding: utf-8 -*-
"""
app/tipos_conta/schemas.py

Entrada e saida (DTOs Pydantic) do dominio TipoConta.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class TipoContaEntrada(BaseModel):
    descricao: str


class TipoContaSaida(TipoContaEntrada):
    model_config = ConfigDict(from_attributes=True)
    id: int
