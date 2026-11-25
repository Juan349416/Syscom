# -*- coding: utf-8 -*-
"""app/dominios/auth/tokens.py - o cofre de tokens emitidos no login.

Singleton: os tokens emitidos precisam ser os mesmos para a aplicacao inteira.
Fica em memoria de proposito (mantem o exemplo didatico sem dependencias
extras) - reiniciar o servidor invalida todos. Em producao isto viraria JWT
assinado ou Redis; a interface (emitir / dono_do_token) nao mudaria.
"""
from __future__ import annotations

import secrets
from typing import Dict, Optional

from app.dominios.auth.models import Usuario


class GerenciadorDeTokens:
    _instancia: "GerenciadorDeTokens | None" = None

    def __new__(cls) -> "GerenciadorDeTokens":
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._tokens = {}
        return cls._instancia

    def emitir(self, usuario: Usuario) -> str:
        token = secrets.token_hex(16)
        self._tokens[token] = usuario
        return token

    def dono_do_token(self, token: str) -> Optional[Usuario]:
        return self._tokens.get(token)

    def revogar(self, token: str) -> None:
        self._tokens.pop(token, None)

    def limpar(self) -> None:
        self._tokens: Dict[str, Usuario] = {}
