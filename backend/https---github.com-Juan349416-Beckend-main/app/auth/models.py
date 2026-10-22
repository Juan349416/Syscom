# -*- coding: utf-8 -*-
"""app/auth/models.py — a entidade Usuario."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Usuario:
    nome: str
    login: str
    senha_hash: str
    perfil: str = "FUNCIONARIO"
    id: Optional[int] = None
