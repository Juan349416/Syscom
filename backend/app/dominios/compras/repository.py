# -*- coding: utf-8 -*-
"""app/compras/repository.py — as consultas do dominio Compra (RF013)."""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from sqlalchemy import select

from app.arquitetura.repository.base import RepositorioSQLAlchemy
from app.dominios.compras.models import Compra


class CompraRepositorio(RepositorioSQLAlchemy):
    classe_entidade = Compra

    def listar(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
               fornecedor_id: Optional[int] = None) -> List[Compra]:
        """RF013: relatorio de compras com filtro de periodo e/ou fornecedor."""
        stmt = select(Compra)
        if data_inicio:
            stmt = stmt.where(Compra.data_compra >= data_inicio)
        if data_fim:
            stmt = stmt.where(Compra.data_compra <= data_fim)
        if fornecedor_id:
            stmt = stmt.where(Compra.fornecedor_id == fornecedor_id)
        compras = list(self.db.scalars(stmt))
        for compra in compras:
            _ = compra.itens  # forca carregar os itens antes de devolver
        return compras
