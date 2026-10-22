# -*- coding: utf-8 -*-
"""
app/formas_pagamento/controller.py

As rotas do dominio FormaPagamento. `get_forma_pagamento_repositorio" e
exportado porque compras/controller.py e vendas/controller.py precisam
consultar a forma de pagamento escolhida ao gerar o financeiro.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.controller import get_usuario_logado
from app.auth.models import Usuario
from app.database import get_db
from app.nucleo.erros import NaoEncontradoError
from app.formas_pagamento import schemas
from app.formas_pagamento.models import FormaPagamento
from app.formas_pagamento.repository import FormaPagamentoRepositorio
from app.formas_pagamento.service import FormaPagamentoService


def get_forma_pagamento_repositorio(db: Session = Depends(get_db)) -> FormaPagamentoRepositorio:
    return FormaPagamentoRepositorio(db)


def get_forma_pagamento_service(
    db: Session = Depends(get_db),
    repositorio: FormaPagamentoRepositorio = Depends(get_forma_pagamento_repositorio),
) -> FormaPagamentoService:
    return FormaPagamentoService(db, repositorio)


router = APIRouter(prefix="/formas-pagamento", tags=["Formas de pagamento"])


@router.post("", response_model=schemas.FormaPagamentoSaida, status_code=status.HTTP_201_CREATED)
def criar(entrada: schemas.FormaPagamentoEntrada,
          servico: FormaPagamentoService = Depends(get_forma_pagamento_service),
          _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.criar(FormaPagamento(**entrada.model_dump()))


@router.get("", response_model=list[schemas.FormaPagamentoSaida])
def listar(servico: FormaPagamentoService = Depends(get_forma_pagamento_service),
           _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.listar()


@router.get("/{id_}", response_model=schemas.FormaPagamentoSaida)
def buscar(id_: int, servico: FormaPagamentoService = Depends(get_forma_pagamento_service),
           _usuario: Usuario = Depends(get_usuario_logado)):
    try:
        return servico.buscar(id_)
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro))


@router.delete("/{id_}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(id_: int, servico: FormaPagamentoService = Depends(get_forma_pagamento_service),
            _usuario: Usuario = Depends(get_usuario_logado)):
    servico.excluir(id_)
