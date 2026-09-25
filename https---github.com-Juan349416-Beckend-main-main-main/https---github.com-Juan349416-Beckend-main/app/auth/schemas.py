# -*- coding: utf-8 -*-
"""app/auth/schemas.py — entrada e saida do dominio de autenticacao."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class TokenSaida(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UsuarioSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    login: str
    perfil: str
