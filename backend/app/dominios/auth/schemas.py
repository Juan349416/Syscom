# -*- coding: utf-8 -*-
"""app/auth/schemas.py — entrada e saida do dominio de autenticacao."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class TokenSaida(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UsuarioSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    login: str
    perfil: str


class UsuarioEntrada(BaseModel):
    nome: str = Field(min_length=2, max_length=80)
    login: str = Field(min_length=3, max_length=40)
    senha: str = Field(min_length=6, max_length=72)
    perfil: str = Field(default="FUNCIONARIO", pattern="^(ADMIN|FUNCIONARIO)$")
