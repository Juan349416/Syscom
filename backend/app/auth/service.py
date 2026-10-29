# -*- coding: utf-8 -*-
"""
app/auth/service.py

RF015 / RNF-S001: cadastro de usuario, login e o "quem e o dono deste
token". `TOKENS` fica em memoria de proposito (mantem o exemplo
didatico sem dependencias extras) - reiniciar o servidor invalida todos.
"""

from __future__ import annotations

import hashlib
import secrets
from typing import Optional

from sqlalchemy.orm import Session

from app.nucleo.erros import CredenciaisInvalidasError, LoginJaCadastradoError
from app.auth.models import Usuario
from app.auth.repository import UsuarioRepositorio

TOKENS: dict[str, Usuario] = {}  # token -> usuario (simples, em memoria)


def gerar_hash_senha(senha: str) -> str:
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()


class AuthService:

    def __init__(self, db: Session, usuarios: UsuarioRepositorio):
        self.db = db
        self.usuarios = usuarios

    def garantir_admin_inicial(self) -> None:
        """Cria o usuario admin/admin123 na primeira execucao."""
        if not self.usuarios.existe_algum():
            self.usuarios.adicionar(Usuario(
                nome="Administrador", login="admin",
                senha_hash=gerar_hash_senha("admin123"), perfil="ADMIN",
            ))
            self.db.commit()

    def cadastrar_usuario(self, nome: str, login: str, senha: str, perfil: str) -> Usuario:
        if self.usuarios.buscar_por_login(login) is not None:
            raise LoginJaCadastradoError(f"Ja existe um usuario com o login '{login}'.")
        usuario = Usuario(nome=nome, login=login, senha_hash=gerar_hash_senha(senha), perfil=perfil)
        self.usuarios.adicionar(usuario)
        self.db.commit()
        return usuario

    def listar_usuarios(self) -> list[Usuario]:
        return self.usuarios.listar_todos()

    def login(self, login: str, senha: str) -> str:
        usuario = self.usuarios.buscar_por_login(login)
        if usuario is None or usuario.senha_hash != gerar_hash_senha(senha):
            raise CredenciaisInvalidasError("Login ou senha invalidos.")
        token = secrets.token_hex(16)
        TOKENS[token] = usuario
        return token

    @staticmethod
    def usuario_do_token(token: str) -> Optional[Usuario]:
        """RNF-S001: usado pela dependencia de autenticacao em controller.py."""
        return TOKENS.get(token)
