# -*- coding: utf-8 -*-
"""
app/clientes/schemas.py

Entrada e saida (DTOs Pydantic) do dominio Cliente.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class ClienteEntrada(BaseModel):
    nome: str
    cpf: str
    rg: str = ""
    endereco: str = ""
    telefone: str = ""


class ClienteSaida(ClienteEntrada):
    model_config = ConfigDict(from_attributes=True)
    id: int
