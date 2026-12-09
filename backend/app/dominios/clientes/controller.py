# -*- coding: utf-8 -*-
"""
app/dominios/clientes/controller.py

As rotas do dominio Cliente: os 5 endpoints basicos (criar, listar, buscar,
atualizar, excluir), protegidos por login (RNF-S001). So' traduz HTTP <-> Service: a
montagem do service (sessao -> Unit of Work -> Fabrica -> Service) e' feita
pela injecao de dependencias (arquitetura/injecao_dependencia/providers.py)
e as recusas de negocio viram HTTP no app/main.py.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, status

from app.arquitetura.injecao_dependencia.providers import fornecer_servico, get_usuario_logado
from app.dominios.auth.models import Usuario
from app.dominios.clientes import schemas
from app.dominios.clientes.models import Cliente
from app.dominios.clientes.service import ClienteService

get_servico = fornecer_servico(ClienteService)

router = APIRouter(prefix="/clientes", tags=["Clientes"])


@router.post("", response_model=schemas.ClienteSaida, status_code=status.HTTP_201_CREATED)
def criar(entrada: schemas.ClienteEntrada, servico: ClienteService = Depends(get_servico),
          _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.criar(Cliente(**entrada.model_dump()))


@router.get("", response_model=list[schemas.ClienteSaida])
def listar(servico: ClienteService = Depends(get_servico),
           _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.listar()


@router.get("/{id_}", response_model=schemas.ClienteSaida)
def buscar(id_: int, servico: ClienteService = Depends(get_servico),
           _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.buscar(id_)


@router.put("/{id_}", response_model=schemas.ClienteSaida)
def atualizar(id_: int, entrada: schemas.ClienteEntrada, servico: ClienteService = Depends(get_servico),
              _usuario: Usuario = Depends(get_usuario_logado)):
    return servico.atualizar(id_, entrada.model_dump())


@router.delete("/{id_}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(id_: int, servico: ClienteService = Depends(get_servico),
            _usuario: Usuario = Depends(get_usuario_logado)):
    servico.excluir(id_)
