# -*- coding: utf-8 -*-
"""app/financeiro/service.py — RF011 / RF014: baixa de parcela e relatorio de contas."""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from sqlalchemy.orm import Session

from app.nucleo.erros import NaoEncontradoError
from app.financeiro.models import Financeiro, FinanceiroParcela
from app.financeiro.repository import FinanceiroParcelaRepositorio, FinanceiroRepositorio


class FinanceiroService:

    def __init__(self, db: Session, financeiros: FinanceiroRepositorio, parcelas: FinanceiroParcelaRepositorio):
        self.db = db
        self.financeiros = financeiros
        self.parcelas = parcelas

    def dar_baixa_em_parcela(self, id_parcela: int, data_pagamento: Optional[date] = None) -> FinanceiroParcela:
        data_pagamento = data_pagamento or date.today()
        parcela = self.parcelas.buscar_por_id(id_parcela)
        if parcela is None:
            raise NaoEncontradoError("Parcela nao encontrada.")
        parcela.dar_baixa(data_pagamento)  # regra no proprio objeto de dominio
        self.db.commit()
        return parcela

    def relatorio_contas(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
                          pagar_ou_receber: Optional[int] = None) -> List[Financeiro]:
        return self.financeiros.listar(data_inicio, data_fim, pagar_ou_receber)
