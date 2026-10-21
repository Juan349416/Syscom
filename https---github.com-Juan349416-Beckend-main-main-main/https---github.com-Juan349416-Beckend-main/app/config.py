"""PADRAO: Singleton.

O sistema inteiro precisa enxergar A MESMA configuracao (url do banco,
limite de vendas por CPF, dados do admin inicial). Se cada modulo criasse
a sua propria, duas partes do programa poderiam discordar sobre qual e' o
banco -- e esse tipo de bug e' dificil de achar.

O Singleton resolve isso guardando a unica instancia dentro da propria
classe: `Configuracao()` chamado em dez lugares devolve o mesmo objeto.
"""
from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()  # le o arquivo .env (se existir) antes de qualquer Configuracao()

# Banco padrao: PostgreSQL local. Sobrescreva com a variavel DATABASE_URL
# (no .env ou no ambiente) -- e' o UNICO lugar onde a URL do banco e' definida.
URL_PADRAO = "postgresql+psycopg2://postgres:postgres@10.5.10.10:5432/SisCom"


def normalizar_url(url: str) -> str:
    """Aceita as formas comuns (postgres://, postgresql://) e devolve uma URL
    que o SQLAlchemy 2 entende, usando o driver psycopg2."""
    url = url.strip()
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg2://" + url[len("postgresql://"):]
    return url


class Configuracao:
    _instancia: "Configuracao | None" = None

    def __new__(cls) -> "Configuracao":
        # E' aqui que o Singleton acontece: so' na primeira chamada um objeto
        # novo e' criado; da segunda em diante devolve-se o que ja existe.
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._inicializar()
        return cls._instancia

    def _inicializar(self) -> None:
        self.database_url: str = normalizar_url(os.getenv("DATABASE_URL") or URL_PADRAO)
        self.titulo: str = "SisCom - Sistema Comercial"
        self.versao: str = "2.0.0"
        self.arquivo_de_log: str = "siscom.log"

        # RNF-P004: quantas vendas um mesmo CPF pode fazer no mes.
        self.limite_vendas_por_cpf_no_mes: int = 3

        # RF015: usuario criado na primeira execucao, para dar o primeiro login.
        self.admin_login: str = "admin"
        self.admin_senha: str = "admin123"

    @classmethod
    def redefinir(cls) -> None:
        """Usado so' em teste: joga fora a instancia e permite recriar."""
        cls._instancia = None
