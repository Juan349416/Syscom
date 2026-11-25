# -*- coding: utf-8 -*-
"""app/financeiro/repository.py — as consultas do dominio Financeiro (RF014)."""

from __future__ import annotations

from typing import List, Optional
from datetime import date

from sqlalchemy import select

from app.arquitetura.repository.base import RepositorioSQLAlchemy
from app.dominios.financeiro.models import Financeiro, FinanceiroParcela


class FinanceiroRepositorio(RepositorioSQLAlchemy):
    classe_entidade = Financeiro

    def listar(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
               pagar_ou_receber: Optional[int] = None) -> List[Financeiro]:
        """RF014: relatorio de contas a pagar/receber com filtro de periodo."""
        stmt = select(Financeiro)
        if data_inicio:
            stmt = stmt.where(Financeiro.data_conta >= data_inicio)
        if data_fim:
            stmt = stmt.where(Financeiro.data_conta <= data_fim)
        if pagar_ou_receber is not None:
            stmt = stmt.where(Financeiro.pagar_ou_receber == pagar_ou_receber)
        financeiros = list(self.db.scalars(stmt))
        for financeiro in financeiros:
            _ = financeiro.parcelas  # forca carregar as parcelas antes de devolver
        return financeiros


class FinanceiroParcelaRepositorio(RepositorioSQLAlchemy):
    classe_entidade = FinanceiroParcela
