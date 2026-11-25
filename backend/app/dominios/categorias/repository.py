# -*- coding: utf-8 -*-
"""
app/categorias/repository.py

As consultas do dominio Categoria. O CRUD generico vem de
app/arquitetura/repository/base.py - aqui so declaramos qual entidade este
repositorio trata.
"""

from __future__ import annotations

from app.arquitetura.repository.base import RepositorioSQLAlchemy
from app.dominios.categorias.models import Categoria


class CategoriaRepositorio(RepositorioSQLAlchemy):
    classe_entidade = Categoria
