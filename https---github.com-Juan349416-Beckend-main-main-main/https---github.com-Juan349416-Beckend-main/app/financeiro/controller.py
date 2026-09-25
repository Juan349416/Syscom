# -*- coding: utf-8 -*-
"""
app/financeiro/controller.py

As rotas do dominio Financeiro (baixa de parcela e relatorio de
contas). `get_financeiro_repositorio` e exportado porque
compras/controller.py e vendas/controller.py precisam registrar a
conta a pagar/receber ao fechar uma compra/venda.
"""

from __future__ import annotations

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.auth.controller import get_usuario_logado
from app.auth.models import Usuario
from app.database import get_db
from app.nucleo.erros import NaoEncontradoError
from app.financeiro import schemas
from app.financeiro.repository import FinanceiroParcelaRepositorio, FinanceiroRepositorio
from app.financeiro.service import FinanceiroService


def get_financeiro_repositorio(db: Session = Depends(get_db)) -> FinanceiroRepositorio:
    return FinanceiroRepositorio(db)


def get_parcela_repositorio(db: Session = Depends(get_db)) -> FinanceiroParcelaRepositorio:
    return FinanceiroParcelaRepositorio(db)


def get_financeiro_service(
    db: Session = Depends(get_db),
    financeiros: FinanceiroRepositorio = Depends(get_financeiro_repositorio),
    parcelas: FinanceiroParcelaRepositorio = Depends(get_parcela_repositorio),
) -> FinanceiroService:
    return FinanceiroService(db, financeiros, parcelas)


router = APIRouter(prefix="/financeiro", tags=["Financeiro"])


@router.post("/parcelas/{id_parcela}/baixa", response_model=schemas.ParcelaSaida)
def dar_baixa(id_parcela: int, entrada: schemas.BaixaEntrada,
              servico: FinanceiroService = Depends(get_financeiro_service),
              _usuario: Usuario = Depends(get_usuario_logado)):
    try:
        return servico.dar_baixa_em_parcela(id_parcela, entrada.data_pagamento)
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro))


@router.get("/contas", response_model=list[schemas.FinanceiroSaida])
def relatorio_contas(
    data_inicio: Optional[date] = Query(default=None),
    data_fim: Optional[date] = Query(default=None),
    pagar_ou_receber: Optional[int] = Query(default=None, ge=0, le=1, description="0=a pagar, 1=a receber"),
    servico: FinanceiroService = Depends(get_financeiro_service),
    _usuario: Usuario = Depends(get_usuario_logado),
):
    return servico.relatorio_contas(data_inicio, data_fim, pagar_ou_receber)
