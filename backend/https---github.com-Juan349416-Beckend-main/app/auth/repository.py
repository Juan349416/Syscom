# -*- coding: utf-8 -*-
"""app/auth/repository.py — as consultas do dominio Usuario."""

from __future__ import annotations

from typing import Optional

from sqlalchemy import select

from app.nucleo.repository_base import RepositorioBase
from app.auth.models import Usuario


class UsuarioRepositorio(RepositorioBase):
    classe_entidade = Usuario

    def buscar_por_login(self, login: str) -> Optional[Usuario]:
        stmt = select(Usuario).where(Usuario.login == login)
        return self.db.scalars(stmt).first()

    def existe_algum(self) -> bool:
        return self.db.scalars(select(Usuario)).first() is not None
