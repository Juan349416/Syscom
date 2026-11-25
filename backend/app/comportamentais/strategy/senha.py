"""PADRAO COMPORTAMENTAL: Strategy (GoF) - COMO GUARDAR A SENHA (RNF-S001).

O AuthService pede "gere o hash" sem saber se por tras esta' SHA-256 ou
bcrypt. Trocar o algoritmo e' trocar o objeto injetado - o service nao muda.
"""
from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod


class EstrategiaDeSenha(ABC):
    @abstractmethod
    def gerar_hash(self, senha: str) -> str:
        ...

    @abstractmethod
    def conferir(self, senha: str, senha_hash: str) -> bool:
        ...


class HashSha256(EstrategiaDeSenha):
    """O mesmo algoritmo do `SecurityUtil` da versao Java do SisCom.
    Simples de proposito: nao depende de biblioteca externa."""

    def gerar_hash(self, senha: str) -> str:
        return hashlib.sha256(senha.encode("utf-8")).hexdigest()

    def conferir(self, senha: str, senha_hash: str) -> bool:
        return self.gerar_hash(senha) == senha_hash


class HashBcrypt(EstrategiaDeSenha):
    """Alternativa de producao. So' precisa do pacote `bcrypt` se for usada."""

    def __init__(self) -> None:
        import bcrypt  # importado so' aqui, para nao virar dependencia obrigatoria

        self._bcrypt = bcrypt

    def gerar_hash(self, senha: str) -> str:
        return self._bcrypt.hashpw(senha.encode(), self._bcrypt.gensalt()).decode()

    def conferir(self, senha: str, senha_hash: str) -> bool:
        return self._bcrypt.checkpw(senha.encode(), senha_hash.encode())
