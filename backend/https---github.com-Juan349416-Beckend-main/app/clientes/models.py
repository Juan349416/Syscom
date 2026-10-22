# -*- coding: utf-8 -*-
"""
app/clientes/models.py

A entidade de dominio Cliente - uma dataclass Python pura, sem
dependencia de banco ou de FastAPI (Domain Model de Fowler).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Cliente:
    nome: str
    cpf: str
    rg: str = ""
    endereco: str = ""
    telefone: str = ""
    id: Optional[int] = None
