# -*- coding: utf-8 -*-
"""
app/dominios/relatorios/controller.py

RF012 / RF013 (vendas e compras), mais:
  - GET /relatorios/consolidado -> arvore de relatorios (Composite)
  - GET /relatorios/exportar    -> arquivo CSV/JSON (Adapter)
"""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, Response

from app.arquitetura.injecao_dependencia.providers import get_fachada, get_usuario_logado
from app.dominios.auth.models import Usuario
from app.dominios.compras import schemas as compras_schemas
from app.dominios.relatorios import schemas
from app.dominios.vendas import schemas as vendas_schemas
from app.estruturais.facade.comercial_facade import ComercialFacade

router = APIRouter(prefix="/relatorios", tags=["Relatorios"])


@router.get("/vendas", response_model=List[vendas_schemas.VendaSaida])
def relatorio_vendas(
    data_inicio: Optional[date] = Query(default=None),
    data_fim: Optional[date] = Query(default=None),
    cliente_id: Optional[int] = Query(default=None),
    fachada: ComercialFacade = Depends(get_fachada),
    _usuario: Usuario = Depends(get_usuario_logado),
):
    return fachada.relatorio_vendas(data_inicio, data_fim, cliente_id)


@router.get("/compras", response_model=List[compras_schemas.CompraSaida])
def relatorio_compras(
    data_inicio: Optional[date] = Query(default=None),
    data_fim: Optional[date] = Query(default=None),
    fornecedor_id: Optional[int] = Query(default=None),
    fachada: ComercialFacade = Depends(get_fachada),
    _usuario: Usuario = Depends(get_usuario_logado),
):
    return fachada.relatorio_compras(data_inicio, data_fim, fornecedor_id)


@router.get("/consolidado", response_model=schemas.RelatorioSaida)
def relatorio_consolidado(
    data_inicio: Optional[date] = Query(default=None),
    data_fim: Optional[date] = Query(default=None),
    fachada: ComercialFacade = Depends(get_fachada),
    _usuario: Usuario = Depends(get_usuario_logado),
):
    return fachada.relatorio_consolidado(data_inicio, data_fim)


@router.get("/exportar")
def exportar_relatorio(
    relatorio: str = Query(default="consolidado", description="vendas | compras | consolidado"),
    formato: str = Query(default="csv", description="csv | json"),
    data_inicio: Optional[date] = Query(default=None),
    data_fim: Optional[date] = Query(default=None),
    fachada: ComercialFacade = Depends(get_fachada),
    _usuario: Usuario = Depends(get_usuario_logado),
):
    conteudo, media_type, nome_do_arquivo = fachada.exportar_relatorio(relatorio, formato, data_inicio, data_fim)
    return Response(content=conteudo, media_type=media_type,
                    headers={"Content-Disposition": f'attachment; filename="{nome_do_arquivo}"'})
