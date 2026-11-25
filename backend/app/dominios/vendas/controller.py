# -*- coding: utf-8 -*-
"""app/dominios/vendas/controller.py - a rota de registrar uma venda (RF006).
Fala so' com a Facade; nenhuma regra de negocio aqui."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status

from app.arquitetura.injecao_dependencia.providers import get_fachada, get_usuario_logado
from app.dominios.auth.models import Usuario
from app.dominios.vendas import schemas
from app.dominios.vendas.models import ItemVenda
from app.estruturais.facade.comercial_facade import ComercialFacade

router = APIRouter(prefix="/vendas", tags=["Vendas"])


@router.post("", response_model=schemas.VendaSaida, status_code=status.HTTP_201_CREATED)
def registrar_venda(entrada: schemas.VendaEntrada, fachada: ComercialFacade = Depends(get_fachada),
                    _usuario: Usuario = Depends(get_usuario_logado)):
    itens = [ItemVenda(**item.model_dump()) for item in entrada.itens]
    return fachada.registrar_venda(entrada.cliente_id, itens, entrada.forma_pagamento_id,
                                   entrada.data_venda)
