# -*- coding: utf-8 -*-
"""
app/produtos/controller.py

As rotas do dominio Produto. `get_produto_repositorio` e exportado
porque compras/controller.py e vendas/controller.py precisam consultar
(e atualizar) produtos ao registrar uma compra/venda.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.controller import get_usuario_logado
from app.auth.models import Usuario
from app.database import get_db
from app.nucleo.erros import NaoEncontradoError
from app.produtos import schemas
from app.produtos.models import Produto
from app.produtos.repository import ProdutoRepositorio
from app.produtos.service import ProdutoService


def get_produto_repositorio(db: Session = Depends(get_db)) -> ProdutoRepositorio:
    return ProdutoRepositorio(db)


def get_produto_service(
    db: Session = Depends(get_db),
    repositorio: ProdutoRepositorio = Depends(get_produto_repositorio),
) -> ProdutoService:
    return ProdutoService(db, repositorio)


router = APIRouter(prefix="/produtos", tags=["Produtos"])


@router.post("", response_model=schemas.ProdutoSaida, status_code=status.HTTP_201_CREATED)
def criar(entrada: schemas.ProdutoEntrada, servico: ProdutoService = Depends(get_produto_service),
          _usuario: Usuario = Depends(get_usuario_logado)):
    try:
        return servico.criar(Produto(**entrada.model_dump()))
    except NaoEncontradoError as erro:  # RF005: categoria inexistente
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro))


@router.get("", response_model=list[schemas.ProdutoSaida])
def listar(servico: ProdutoService = Depends(get_produto_service),
           _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.listar()


@router.get("/{id_}", response_model=schemas.ProdutoSaida)
def buscar(id_: int, servico: ProdutoService = Depends(get_produto_service),
           _usuario: Usuario = Depends(get_usuario_logado)):
    try:
        return servico.buscar(id_)
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro))


@router.delete("/{id_}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(id_: int, servico: ProdutoService = Depends(get_produto_service),
            _usuario: Usuario = Depends(get_usuario_logado)):
    servico.excluir(id_)
