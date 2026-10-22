# -*- coding: utf-8 -*-
"""
app/categorias/models.py

A entidade de dominio Categoria - uma dataclass Python pura, sem
dependencia de banco ou de FastAPI (Domain Model de Fowler).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Categoria:
    nome: str
    id: Optional[int] = None
