# -*- coding: utf-8 -*-
"""
app/categorias/repository.py

As consultas do dominio Categoria. O CRUD generico vem de
app/nucleo/repository_base.py - aqui so declaramos qual entidade este
repositorio trata.
"""

from __future__ import annotations

from app.nucleo.repository_base import RepositorioBase
from app.categorias.models import Categoria


class CategoriaRepositorio(RepositorioBase):
    classe_entidade = Categoria
