# -*- coding: utf-8 -*-
"""
app/fornecedores/controller.py

As rotas do dominio Fornecedor: os 4 endpoints basicos (criar, listar,
buscar, excluir), protegidos por login (RNF-S001). Tambem monta a
injecao de dependencias deste dominio (get_db -> Repositorio -> Service)
e exporta `get_fornecedor_repositorio`, usado por outros dominios que
precisam validar um fornecedor (ex.: compras, vendas).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.controller import get_usuario_logado
from app.auth.models import Usuario
from app.database import get_db
from app.nucleo.erros import NaoEncontradoError
from app.fornecedores import schemas
from app.fornecedores.models import Fornecedor
from app.fornecedores.repository import FornecedorRepositorio
from app.fornecedores.service import FornecedorService


def get_fornecedor_repositorio(db: Session = Depends(get_db)) -> FornecedorRepositorio:
    return FornecedorRepositorio(db)


def get_fornecedor_service(
    db: Session = Depends(get_db),
    repositorio: FornecedorRepositorio = Depends(get_fornecedor_repositorio),
) -> FornecedorService:
    return FornecedorService(db, repositorio)


router = APIRouter(prefix="/fornecedores", tags=["Fornecedores"])


@router.post("", response_model=schemas.FornecedorSaida, status_code=status.HTTP_201_CREATED)
def criar(entrada: schemas.FornecedorEntrada, servico: FornecedorService = Depends(get_fornecedor_service),
          _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.criar(Fornecedor(**entrada.model_dump()))


@router.get("", response_model=list[schemas.FornecedorSaida])
def listar(servico: FornecedorService = Depends(get_fornecedor_service),
           _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.listar()


@router.get("/{id_}", response_model=schemas.FornecedorSaida)
def buscar(id_: int, servico: FornecedorService = Depends(get_fornecedor_service),
           _usuario: Usuario = Depends(get_usuario_logado)):
    try:
        return servico.buscar(id_)
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro))


@router.delete("/{id_}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(id_: int, servico: FornecedorService = Depends(get_fornecedor_service),
            _usuario: Usuario = Depends(get_usuario_logado)):
    servico.excluir(id_)
