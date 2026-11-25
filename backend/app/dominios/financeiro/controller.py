# -*- coding: utf-8 -*-
"""app/dominios/financeiro/controller.py - baixa de parcela (RF011) e relatorio de contas (RF014)."""

from __future__ import annotations

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.arquitetura.injecao_dependencia.providers import get_fachada, get_usuario_logado
from app.dominios.auth.models import Usuario
from app.dominios.financeiro import schemas
from app.estruturais.facade.comercial_facade import ComercialFacade

router = APIRouter(prefix="/financeiro", tags=["Financeiro"])


@router.post("/parcelas/{id_parcela}/baixa", response_model=schemas.ParcelaSaida)
def dar_baixa(id_parcela: int, entrada: schemas.BaixaEntrada,
              fachada: ComercialFacade = Depends(get_fachada),
              _usuario: Usuario = Depends(get_usuario_logado)):
    return fachada.dar_baixa_em_parcela(id_parcela, entrada.data_pagamento)


@router.get("/contas", response_model=list[schemas.FinanceiroSaida])
def relatorio_contas(
    data_inicio: Optional[date] = Query(default=None),
    data_fim: Optional[date] = Query(default=None),
    pagar_ou_receber: Optional[int] = Query(default=None, ge=0, le=1, description="0=a pagar, 1=a receber"),
    fachada: ComercialFacade = Depends(get_fachada),
    _usuario: Usuario = Depends(get_usuario_logado),
):
    return fachada.relatorio_contas(data_inicio, data_fim, pagar_ou_receber)
