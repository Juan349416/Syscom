# -*- coding: utf-8 -*-
"""
app/fornecedores/repository.py

As consultas do dominio Fornecedor. O CRUD generico vem de
app/nucleo/repository_base.py - aqui so declaramos qual entidade este
repositorio trata.
"""

from __future__ import annotations

from app.nucleo.repository_base import RepositorioBase
from app.fornecedores.models import Fornecedor


class FornecedorRepositorio(RepositorioBase):
    classe_entidade = Fornecedor
