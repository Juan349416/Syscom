"""PADRAO: Strategy (GoF), em dois lugares.

1) COMO PARCELAR (RNF-P009/P010/P011)
   Antes isso era um `if forma.avista_aprazo == 0: ... else: ...` espalhado.
   Cada politica de parcelamento agora e' uma classe com o mesmo metodo
   `gerar_parcelas`. Criar "entrada + 2x" amanha e' escrever mais uma
   classe -- nao e' mexer no VendaService.

2) COMO GUARDAR A SENHA (RNF-S001)
   O AuthService pede "gere o hash" sem saber se por tras esta' SHA-256 ou
   bcrypt. Trocar o algoritmo e' trocar o objeto injetado.
"""
from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod
from datetime import date, timedelta
from typing import List

from app.comercial.models import FinanceiroParcela, FormaPagamento


# ---------------------------------------------------------------------------
# Strategy 1: parcelamento
# ---------------------------------------------------------------------------
class EstrategiaDeParcelamento(ABC):
    """A interface comum. Quem usa so' conhece esta assinatura."""

    @abstractmethod
    def gerar_parcelas(self, data_base: date, valor_total: float,
                       forma: FormaPagamento) -> List[FinanceiroParcela]:
        ...

    @staticmethod
    def _montar(numeros_e_datas, valor_total: float) -> List[FinanceiroParcela]:
        """Divide o valor e joga a sobra de centavos na ultima parcela, para
        a soma das parcelas bater exatamente com o total."""
        quantidade = len(numeros_e_datas)
        valor_parcela = round(valor_total / quantidade, 2)
        parcelas: List[FinanceiroParcela] = []
        for indice, (numero, vencimento) in enumerate(numeros_e_datas, start=1):
            valor = (round(valor_total - valor_parcela * (quantidade - 1), 2)
                     if indice == quantidade else valor_parcela)
            parcelas.append(FinanceiroParcela(
                n_parcela=numero, data_vencimento=vencimento,
                valor_original=valor, valor_final=valor,
            ))
        return parcelas


class PagamentoAVista(EstrategiaDeParcelamento):
    """RNF-P009: a vista vira uma unica parcela, vencendo no proprio dia."""

    def gerar_parcelas(self, data_base, valor_total, forma):
        return self._montar([(1, data_base)], valor_total)


class PagamentoAPrazo(EstrategiaDeParcelamento):
    """RNF-P011: quem manda no numero de parcelas e no intervalo entre elas
    e' a forma de pagamento escolhida."""

    def gerar_parcelas(self, data_base, valor_total, forma):
        quantidade = max(forma.qtde_parcela, 1)
        prazo = max(forma.prazo, 1)
        datas = [(numero, data_base + timedelta(days=prazo * numero))
                 for numero in range(1, quantidade + 1)]
        return self._montar(datas, valor_total)


class SeletorDeParcelamento:
    """Factory Method simples: olha a forma de pagamento e devolve a
    estrategia certa. Concentra num lugar so' o unico `if` que sobrou."""

    @staticmethod
    def escolher(forma: FormaPagamento) -> EstrategiaDeParcelamento:
        if forma.e_a_vista() or forma.qtde_parcela <= 1:
            return PagamentoAVista()
        return PagamentoAPrazo()


# ---------------------------------------------------------------------------
# Strategy 2: senha
# ---------------------------------------------------------------------------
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
    """Alternativa de producao. Se o pacote `bcrypt` nao estiver instalado,
    a classe nem chega a ser usada -- o sistema continua com SHA-256."""

    def __init__(self) -> None:
        import bcrypt  # importado so' aqui, para nao virar dependencia obrigatoria

        self._bcrypt = bcrypt

    def gerar_hash(self, senha: str) -> str:
        return self._bcrypt.hashpw(senha.encode(), self._bcrypt.gensalt()).decode()

    def conferir(self, senha: str, senha_hash: str) -> bool:
        return self._bcrypt.checkpw(senha.encode(), senha_hash.encode())
