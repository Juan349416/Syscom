# -*- coding: utf-8 -*-
"""
app/dominios/auth/service.py

RF015 / RNF-S001: cadastro de usuario, login e "quem e o dono deste token".
O algoritmo de senha e' uma STRATEGY injetada (comportamentais/strategy/senha.py):
trocar SHA-256 por bcrypt e' trocar o objeto, nao este arquivo.
"""

from __future__ import annotations

from typing import List, Optional

from app.arquitetura.service_layer.service_base import ServiceBase
from app.comportamentais.observer.eventos import USUARIO_CADASTRADO, USUARIO_LOGADO
from app.comportamentais.strategy.senha import EstrategiaDeSenha, HashSha256
from app.config import Configuracao
from app.dominios.auth.models import Usuario
from app.dominios.auth.tokens import GerenciadorDeTokens
from app.nucleo.erros import CredenciaisInvalidasError, LoginJaCadastradoError


class AuthService(ServiceBase):

    def __init__(self, uow, fabrica, publicador=None,
                 estrategia_de_senha: Optional[EstrategiaDeSenha] = None,
                 tokens: Optional[GerenciadorDeTokens] = None) -> None:
        super().__init__(uow, fabrica, publicador)
        self.senhas = estrategia_de_senha or HashSha256()   # STRATEGY injetada
        self.tokens = tokens or GerenciadorDeTokens()

    def garantir_admin_inicial(self) -> None:
        """Cria o usuario admin na primeira execucao (RF015)."""
        usuarios = self.fabrica.usuarios()
        if usuarios.existe_algum():
            return
        config = Configuracao()
        with self.uow:
            usuarios.adicionar(Usuario(
                nome="Administrador", login=config.admin_login,
                senha_hash=self.senhas.gerar_hash(config.admin_senha), perfil="ADMIN",
            ))

    def cadastrar_usuario(self, nome: str, login: str, senha: str, perfil: str) -> Usuario:
        usuarios = self.fabrica.usuarios()
        if usuarios.buscar_por_login(login) is not None:
            raise LoginJaCadastradoError(f"Ja existe um usuario com o login '{login}'.")
        usuario = Usuario(nome=nome, login=login, senha_hash=self.senhas.gerar_hash(senha), perfil=perfil)
        with self.uow:
            usuarios.adicionar(usuario)
        self._anunciar(USUARIO_CADASTRADO, login=login, perfil=perfil)
        return usuario

    def listar_usuarios(self) -> List[Usuario]:
        return self.fabrica.usuarios().listar_todos()

    def login(self, login: str, senha: str) -> str:
        usuario = self.fabrica.usuarios().buscar_por_login(login)
        if usuario is None or not self.senhas.conferir(senha, usuario.senha_hash):
            # A mensagem nao diz QUAL dos dois errou, de proposito.
            raise CredenciaisInvalidasError("Login ou senha invalidos.")
        token = self.tokens.emitir(usuario)
        self._anunciar(USUARIO_LOGADO, login=usuario.login, perfil=usuario.perfil)
        return token

    @staticmethod
    def usuario_do_token(token: str) -> Optional[Usuario]:
        """RNF-S001: usado pela dependencia de autenticacao."""
        return GerenciadorDeTokens().dono_do_token(token)
