# -*- coding: utf-8 -*-
"""app/dominios/compras/controller.py - a rota de registrar uma compra (RF007).
Fala so' com a Facade; nenhuma regra de negocio aqui."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status

from app.arquitetura.injecao_dependencia.providers import get_fachada, get_usuario_logado
from app.dominios.auth.models import Usuario
from app.dominios.compras import schemas
from app.dominios.compras.models import ItemCompra
from app.estruturais.facade.comercial_facade import ComercialFacade

router = APIRouter(prefix="/compras", tags=["Compras"])


@router.post("", response_model=schemas.CompraSaida, status_code=status.HTTP_201_CREATED)
def registrar_compra(entrada: schemas.CompraEntrada, fachada: ComercialFacade = Depends(get_fachada),
                     _usuario: Usuario = Depends(get_usuario_logado)):
    itens = [ItemCompra(**item.model_dump()) for item in entrada.itens]
    return fachada.registrar_compra(entrada.fornecedor_id, itens, entrada.forma_pagamento_id,
                                    entrada.data_compra)
