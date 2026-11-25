# -*- coding: utf-8 -*-
"""app/auth/repository.py — as consultas do dominio Usuario."""

from __future__ import annotations

from typing import Optional

from sqlalchemy import select

from app.arquitetura.repository.base import RepositorioSQLAlchemy
from app.dominios.auth.models import Usuario


class UsuarioRepositorio(RepositorioSQLAlchemy):
    classe_entidade = Usuario

    def buscar_por_login(self, login: str) -> Optional[Usuario]:
        stmt = select(Usuario).where(Usuario.login == login)
        return self.db.scalars(stmt).first()

    def existe_algum(self) -> bool:
        return self.db.scalars(select(Usuario)).first() is not None
