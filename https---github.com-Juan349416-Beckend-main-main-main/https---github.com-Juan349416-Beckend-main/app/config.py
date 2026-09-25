"""PADRAO: Singleton.

O sistema inteiro precisa enxergar A MESMA configuracao (url do banco,
limite de vendas por CPF, dados do admin inicial). Se cada modulo criasse
a sua propria, duas partes do programa poderiam discordar sobre qual e' o
banco -- e esse tipo de bug e' dificil de achar.

O Singleton resolve isso guardando a unica instancia dentro da propria
classe: `Configuracao()` chamado em dez lugares devolve o mesmo objeto.
"""
from __future__ import annotations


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
        self.database_url: str = "sqlite:///./siscom.db"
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
