# -*- coding: utf-8 -*-
"""
app/relatorios/controller.py

As rotas de relatorio de vendas e compras. Reaproveita os schemas de
saida de vendas e compras (VendaSaida/CompraSaida) em vez de duplica-los
aqui - o formato de "uma venda" e "uma compra" e definido nos seus
proprios dominios.
"""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, Query

from app.auth.controller import get_usuario_logado
from app.auth.models import Usuario
from app.compras import schemas as compras_schemas
from app.compras.controller import get_compra_repositorio
from app.compras.repository import CompraRepositorio
from app.vendas import schemas as vendas_schemas
from app.vendas.controller import get_venda_repositorio
from app.vendas.repository import VendaRepositorio
from app.relatorios.service import RelatorioService


def get_relatorio_service(
    vendas: VendaRepositorio = Depends(get_venda_repositorio),
    compras: CompraRepositorio = Depends(get_compra_repositorio),
) -> RelatorioService:
    return RelatorioService(vendas, compras)


router = APIRouter(prefix="/relatorios", tags=["Relatorios"])


@router.get("/vendas", response_model=List[vendas_schemas.VendaSaida])
def relatorio_vendas(
    data_inicio: Optional[date] = Query(default=None),
    data_fim: Optional[date] = Query(default=None),
    cliente_id: Optional[int] = Query(default=None),
    servico: RelatorioService = Depends(get_relatorio_service),
    _usuario: Usuario = Depends(get_usuario_logado),
):
    return servico.relatorio_vendas(data_inicio, data_fim, cliente_id)


@router.get("/compras", response_model=List[compras_schemas.CompraSaida])
def relatorio_compras(
    data_inicio: Optional[date] = Query(default=None),
    data_fim: Optional[date] = Query(default=None),
    fornecedor_id: Optional[int] = Query(default=None),
    servico: RelatorioService = Depends(get_relatorio_service),
    _usuario: Usuario = Depends(get_usuario_logado),
):
    return servico.relatorio_compras(data_inicio, data_fim, fornecedor_id)
