# -*- coding: utf-8 -*-
"""
app/fornecedores/repository.py

As consultas do dominio Fornecedor. O CRUD generico vem de
app/arquitetura/repository/base.py - aqui so declaramos qual entidade este
repositorio trata.
"""

from __future__ import annotations

from app.arquitetura.repository.base import RepositorioSQLAlchemy
from app.dominios.fornecedores.models import Fornecedor


class FornecedorRepositorio(RepositorioSQLAlchemy):
    classe_entidade = Fornecedor
