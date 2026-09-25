# -*- coding: utf-8 -*-
"""
app/tipos_conta/models.py

A entidade de dominio TipoConta - uma dataclass Python pura, sem
dependencia de banco ou de FastAPI (Domain Model de Fowler).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class TipoConta:
    descricao: str
    id: Optional[int] = None
