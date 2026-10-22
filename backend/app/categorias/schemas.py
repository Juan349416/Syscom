# -*- coding: utf-8 -*-
"""
app/categorias/schemas.py

Entrada e saida (DTOs Pydantic) do dominio Categoria.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class CategoriaEntrada(BaseModel):
    nome: str


class CategoriaSaida(CategoriaEntrada):
    model_config = ConfigDict(from_attributes=True)
    id: int
