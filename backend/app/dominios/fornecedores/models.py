# -*- coding: utf-8 -*-
"""
app/fornecedores/models.py

A entidade de dominio Fornecedor - uma dataclass Python pura, sem
dependencia de banco ou de FastAPI (Domain Model de Fowler).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Fornecedor:
    nome_fantasia: str
    razao_social: str = ""
    cnpj: str = ""
    id: Optional[int] = None
