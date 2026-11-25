# -*- coding: utf-8 -*-
"""
app/dominios/auth/controller.py

As rotas de autenticacao. A dependencia `get_usuario_logado` (que protege
TODOS os outros dominios) vive na injecao de dependencias, junto do resto
da arvore (arquitetura/injecao_dependencia/providers.py).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.arquitetura.injecao_dependencia.providers import get_admin_logado, get_fachada, get_usuario_logado
from app.dominios.auth import schemas
from app.dominios.auth.models import Usuario
from app.estruturais.facade.comercial_facade import ComercialFacade

router = APIRouter(prefix="/auth", tags=["Autenticacao"])


@router.post("/login", response_model=schemas.TokenSaida)
def login(form: OAuth2PasswordRequestForm = Depends(), fachada: ComercialFacade = Depends(get_fachada)):
    return schemas.TokenSaida(access_token=fachada.login(form.username, form.password))


@router.get("/eu", response_model=schemas.UsuarioSaida)
def quem_sou_eu(usuario: Usuario = Depends(get_usuario_logado)):
    return usuario


@router.get("/usuarios", response_model=list[schemas.UsuarioSaida])
def listar_usuarios(fachada: ComercialFacade = Depends(get_fachada),
                    _admin: Usuario = Depends(get_admin_logado)):
    return fachada.listar_usuarios()


@router.post("/usuarios", response_model=schemas.UsuarioSaida, status_code=status.HTTP_201_CREATED)
def cadastrar_usuario(entrada: schemas.UsuarioEntrada, fachada: ComercialFacade = Depends(get_fachada),
                      _admin: Usuario = Depends(get_admin_logado)):
    """RF015: so' um ADMIN logado cadastra novos usuarios."""
    return fachada.cadastrar_usuario(entrada.nome, entrada.login.strip(), entrada.senha, entrada.perfil)
