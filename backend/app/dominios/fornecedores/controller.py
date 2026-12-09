# -*- coding: utf-8 -*-
"""
app/dominios/fornecedores/controller.py

As rotas do dominio Fornecedor: os 5 endpoints basicos (criar, listar, buscar,
atualizar, excluir), protegidos por login (RNF-S001). So' traduz HTTP <-> Service: a
montagem do service (sessao -> Unit of Work -> Fabrica -> Service) e' feita
pela injecao de dependencias (arquitetura/injecao_dependencia/providers.py)
e as recusas de negocio viram HTTP no app/main.py.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, status

from app.arquitetura.injecao_dependencia.providers import fornecer_servico, get_usuario_logado
from app.dominios.auth.models import Usuario
from app.dominios.fornecedores import schemas
from app.dominios.fornecedores.models import Fornecedor
from app.dominios.fornecedores.service import FornecedorService

get_servico = fornecer_servico(FornecedorService)

router = APIRouter(prefix="/fornecedores", tags=["Fornecedores"])


@router.post("", response_model=schemas.FornecedorSaida, status_code=status.HTTP_201_CREATED)
def criar(entrada: schemas.FornecedorEntrada, servico: FornecedorService = Depends(get_servico),
          _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.criar(Fornecedor(**entrada.model_dump()))


@router.get("", response_model=list[schemas.FornecedorSaida])
def listar(servico: FornecedorService = Depends(get_servico),
           _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.listar()


@router.get("/{id_}", response_model=schemas.FornecedorSaida)
def buscar(id_: int, servico: FornecedorService = Depends(get_servico),
           _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.buscar(id_)


@router.put("/{id_}", response_model=schemas.FornecedorSaida)
def atualizar(id_: int, entrada: schemas.FornecedorEntrada, servico: FornecedorService = Depends(get_servico),
              _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.atualizar(id_, entrada.model_dump())


@router.delete("/{id_}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(id_: int, servico: FornecedorService = Depends(get_servico),
            _usuario: Usuario = Depends(get_usuario_logado)):
    servico.excluir(id_)
