# -*- coding: utf-8 -*-
"""
app/tipos_conta/repository.py

As consultas do dominio TipoConta. O CRUD generico vem de
app/arquitetura/repository/base.py - aqui so declaramos qual entidade este
repositorio trata.
"""

from __future__ import annotations

from app.arquitetura.repository.base import RepositorioSQLAlchemy
from app.dominios.tipos_conta.models import TipoConta


class TipoContaRepositorio(RepositorioSQLAlchemy):
    classe_entidade = TipoConta
