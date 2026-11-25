# -*- coding: utf-8 -*-
"""
app/fornecedores/schemas.py

Entrada e saida (DTOs Pydantic) do dominio Fornecedor.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class FornecedorEntrada(BaseModel):
    nome_fantasia: str
    razao_social: str = ""
    cnpj: str = ""


class FornecedorSaida(FornecedorEntrada):
    model_config = ConfigDict(from_attributes=True)
    id: int
