# -*- coding: utf-8 -*-
"""
app/auth/controller.py

As rotas de autenticacao, e a dependencia `get_usuario_logado`, usada
por TODOS os outros dominios para proteger seus proprios endpoints
(RNF-S001) - por isso ela mora aqui (no dominio dono da regra de
autenticacao) e nao num pacote generico "nucleo".
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.nucleo.erros import CredenciaisInvalidasError, LoginJaCadastradoError
from app.auth import schemas
from app.auth.models import Usuario
from app.auth.repository import UsuarioRepositorio
from app.auth.service import AuthService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def get_usuario_repositorio(db: Session = Depends(get_db)) -> UsuarioRepositorio:
    return UsuarioRepositorio(db)


def get_auth_service(
    db: Session = Depends(get_db),
    usuarios: UsuarioRepositorio = Depends(get_usuario_repositorio),
) -> AuthService:
    return AuthService(db, usuarios)


def get_usuario_logado(token: str = Depends(oauth2_scheme)) -> Usuario:
    """
    Dependencia encadeada: primeiro o FastAPI extrai o token do header
    "Authorization: Bearer <token>" (via oauth2_scheme), depois esta
    funcao pergunta ao AuthService quem e o dono desse token. Qualquer
    endpoint que declarar `Depends(get_usuario_logado)` fica protegido
    automaticamente.
    """
    usuario = AuthService.usuario_do_token(token)
    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalido ou expirado.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return usuario


def get_admin_logado(usuario: Usuario = Depends(get_usuario_logado)) -> Usuario:
    """Igual a get_usuario_logado, mas so' deixa passar o perfil ADMIN (403 para os demais).
    A checagem fica no servidor de proposito: esconder o botao no app nao protege a rota."""
    if usuario.perfil != "ADMIN":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Apenas administradores podem gerenciar usuarios.")
    return usuario


router = APIRouter(prefix="/auth", tags=["Autenticacao"])


@router.post("/login", response_model=schemas.TokenSaida)
def login(form: OAuth2PasswordRequestForm = Depends(), auth_service: AuthService = Depends(get_auth_service)):
    try:
        token = auth_service.login(form.username, form.password)
        return schemas.TokenSaida(access_token=token)
    except CredenciaisInvalidasError as erro:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(erro))


@router.get("/eu", response_model=schemas.UsuarioSaida)
def quem_sou_eu(usuario: Usuario = Depends(get_usuario_logado)):
    return usuario


@router.get("/usuarios", response_model=list[schemas.UsuarioSaida])
def listar_usuarios(auth_service: AuthService = Depends(get_auth_service),
                    _admin: Usuario = Depends(get_admin_logado)):
    return auth_service.listar_usuarios()


@router.post("/usuarios", response_model=schemas.UsuarioSaida, status_code=status.HTTP_201_CREATED)
def cadastrar_usuario(entrada: schemas.UsuarioEntrada, auth_service: AuthService = Depends(get_auth_service),
                      _admin: Usuario = Depends(get_admin_logado)):
    """RF015: so' um ADMIN logado cadastra novos usuarios."""
    try:
        return auth_service.cadastrar_usuario(entrada.nome, entrada.login.strip(), entrada.senha, entrada.perfil)
    except LoginJaCadastradoError as erro:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(erro))
