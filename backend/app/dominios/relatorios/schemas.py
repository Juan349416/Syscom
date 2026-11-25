# -*- coding: utf-8 -*-
"""app/dominios/relatorios/schemas.py - o DTO recursivo do relatorio consolidado (Composite)."""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from pydantic import BaseModel


class LinhaDeRelatorio(BaseModel):
    secao: str
    id: int
    data: Optional[date] = None
    descricao: str
    valor: float


class RelatorioSaida(BaseModel):
    """Uma folha traz `linhas`; um composto traz `secoes` (outros RelatorioSaida)."""
    titulo: str
    total: float
    linhas: List[LinhaDeRelatorio] = []
    secoes: List["RelatorioSaida"] = []
