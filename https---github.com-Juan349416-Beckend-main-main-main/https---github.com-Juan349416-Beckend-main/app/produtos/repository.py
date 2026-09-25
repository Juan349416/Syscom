# -*- coding: utf-8 -*-
"""app/produtos/repository.py — as consultas do dominio Produto."""

from __future__ import annotations

from app.nucleo.repository_base import RepositorioBase
from app.produtos.models import Produto


class ProdutoRepositorio(RepositorioBase):
    classe_entidade = Produto
