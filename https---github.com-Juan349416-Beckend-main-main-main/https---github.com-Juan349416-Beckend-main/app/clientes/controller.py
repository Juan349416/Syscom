# -*- coding: utf-8 -*-
"""
app/clientes/controller.py

As rotas do dominio Cliente: os 4 endpoints basicos (criar, listar,
buscar, excluir), protegidos por login (RNF-S001). Tambem monta a
injecao de dependencias deste dominio (get_db -> Repositorio -> Service)
e exporta `get_cliente_repositorio`, usado por outros dominios que
precisam validar um cliente (ex.: compras, vendas).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.controller import get_usuario_logado
from app.auth.models import Usuario
from app.database import get_db
from app.nucleo.erros import NaoEncontradoError
from app.clientes import schemas
from app.clientes.models import Cliente
from app.clientes.repository import ClienteRepositorio
from app.clientes.service import ClienteService


def get_cliente_repositorio(db: Session = Depends(get_db)) -> ClienteRepositorio:
    return ClienteRepositorio(db)


def get_cliente_service(
    db: Session = Depends(get_db),
    repositorio: ClienteRepositorio = Depends(get_cliente_repositorio),
) -> ClienteService:
    return ClienteService(db, repositorio)


router = APIRouter(prefix="/clientes", tags=["Clientes"])


@router.post("", response_model=schemas.ClienteSaida, status_code=status.HTTP_201_CREATED)
def criar(entrada: schemas.ClienteEntrada, servico: ClienteService = Depends(get_cliente_service),
          _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.criar(Cliente(**entrada.model_dump()))


@router.get("", response_model=list[schemas.ClienteSaida])
def listar(servico: ClienteService = Depends(get_cliente_service),
           _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.listar()


@router.get("/{id_}", response_model=schemas.ClienteSaida)
def buscar(id_: int, servico: ClienteService = Depends(get_cliente_service),
           _usuario: Usuario = Depends(get_usuario_logado)):
    try:
        return servico.buscar(id_)
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro))


@router.delete("/{id_}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(id_: int, servico: ClienteService = Depends(get_cliente_service),
            _usuario: Usuario = Depends(get_usuario_logado)):
    servico.excluir(id_)
