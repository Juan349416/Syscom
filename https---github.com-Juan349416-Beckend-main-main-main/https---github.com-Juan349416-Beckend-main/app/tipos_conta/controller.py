# -*- coding: utf-8 -*-
"""
app/tipos_conta/controller.py

As rotas do dominio TipoConta: os 4 endpoints basicos (criar, listar,
buscar, excluir), protegidos por login (RNF-S001). Tambem monta a
injecao de dependencias deste dominio (get_db -> Repositorio -> Service)
e exporta `get_tipo_conta_repositorio`, usado por outros dominios que
precisam validar um tipo_conta (ex.: compras, vendas).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.controller import get_usuario_logado
from app.auth.models import Usuario
from app.database import get_db
from app.nucleo.erros import NaoEncontradoError
from app.tipos_conta import schemas
from app.tipos_conta.models import TipoConta
from app.tipos_conta.repository import TipoContaRepositorio
from app.tipos_conta.service import TipoContaService


def get_tipo_conta_repositorio(db: Session = Depends(get_db)) -> TipoContaRepositorio:
    return TipoContaRepositorio(db)


def get_tipo_conta_service(
    db: Session = Depends(get_db),
    repositorio: TipoContaRepositorio = Depends(get_tipo_conta_repositorio),
) -> TipoContaService:
    return TipoContaService(db, repositorio)


router = APIRouter(prefix="/tipos-conta", tags=["Tipos de conta"])


@router.post("", response_model=schemas.TipoContaSaida, status_code=status.HTTP_201_CREATED)
def criar(entrada: schemas.TipoContaEntrada, servico: TipoContaService = Depends(get_tipo_conta_service),
          _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.criar(TipoConta(**entrada.model_dump()))


@router.get("", response_model=list[schemas.TipoContaSaida])
def listar(servico: TipoContaService = Depends(get_tipo_conta_service),
           _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.listar()


@router.get("/{id_}", response_model=schemas.TipoContaSaida)
def buscar(id_: int, servico: TipoContaService = Depends(get_tipo_conta_service),
           _usuario: Usuario = Depends(get_usuario_logado)):
    try:
        return servico.buscar(id_)
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro))


@router.delete("/{id_}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(id_: int, servico: TipoContaService = Depends(get_tipo_conta_service),
            _usuario: Usuario = Depends(get_usuario_logado)):
    servico.excluir(id_)
