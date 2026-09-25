# -*- coding: utf-8 -*-
"""
app/categorias/controller.py

As rotas do dominio Categoria: os 4 endpoints basicos (criar, listar,
buscar, excluir), protegidos por login (RNF-S001). Tambem monta a
injecao de dependencias deste dominio (get_db -> Repositorio -> Service)
e exporta `get_categoria_repositorio`, usado por outros dominios que
precisam validar um categoria (ex.: compras, vendas).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.controller import get_usuario_logado
from app.auth.models import Usuario
from app.database import get_db
from app.nucleo.erros import NaoEncontradoError
from app.categorias import schemas
from app.categorias.models import Categoria
from app.categorias.repository import CategoriaRepositorio
from app.categorias.service import CategoriaService


def get_categoria_repositorio(db: Session = Depends(get_db)) -> CategoriaRepositorio:
    return CategoriaRepositorio(db)


def get_categoria_service(
    db: Session = Depends(get_db),
    repositorio: CategoriaRepositorio = Depends(get_categoria_repositorio),
) -> CategoriaService:
    return CategoriaService(db, repositorio)


router = APIRouter(prefix="/categorias", tags=["Categorias"])


@router.post("", response_model=schemas.CategoriaSaida, status_code=status.HTTP_201_CREATED)
def criar(entrada: schemas.CategoriaEntrada, servico: CategoriaService = Depends(get_categoria_service),
          _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.criar(Categoria(**entrada.model_dump()))


@router.get("", response_model=list[schemas.CategoriaSaida])
def listar(servico: CategoriaService = Depends(get_categoria_service),
           _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.listar()


@router.get("/{id_}", response_model=schemas.CategoriaSaida)
def buscar(id_: int, servico: CategoriaService = Depends(get_categoria_service),
           _usuario: Usuario = Depends(get_usuario_logado)):
    try:
        return servico.buscar(id_)
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro))


@router.delete("/{id_}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(id_: int, servico: CategoriaService = Depends(get_categoria_service),
            _usuario: Usuario = Depends(get_usuario_logado)):
    servico.excluir(id_)
