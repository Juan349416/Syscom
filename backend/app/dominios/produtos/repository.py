# -*- coding: utf-8 -*-
"""app/produtos/repository.py — as consultas do dominio Produto."""

from __future__ import annotations

from app.arquitetura.repository.base import RepositorioSQLAlchemy
from app.dominios.produtos.models import Produto


class ProdutoRepositorio(RepositorioSQLAlchemy):
    classe_entidade = Produto
