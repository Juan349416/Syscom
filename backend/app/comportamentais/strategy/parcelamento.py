"""PADRAO COMPORTAMENTAL: Strategy (GoF) - COMO PARCELAR (RNF-P009/P010/P011).

Antes isso era um `if forma.avista_aprazo == 0: ... else: ...` dentro da
entidade `Financeiro.gerar`. Cada politica de parcelamento agora e' uma
classe com o mesmo metodo `gerar_parcelas`. Criar "entrada + 2x" amanha e'
escrever mais uma classe - nada do que ja funciona e' tocado (Aberto/Fechado).

Detalhe corrigido no caminho: dividir com `round(total/n, 2)` em todas as
parcelas faz R$ 100,00 em 3x virar R$ 99,99. Aqui a sobra de centavos vai
para a ultima parcela, e a soma sempre fecha com o total.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date, timedelta
from typing import List, Sequence, Tuple

from app.dominios.financeiro.models import FinanceiroParcela
from app.dominios.formas_pagamento.models import FormaPagamento


class EstrategiaDeParcelamento(ABC):
    """A interface comum. Quem usa so' conhece esta assinatura."""

    @abstractmethod
    def gerar_parcelas(self, data_base: date, valor_total: float,
                       forma: FormaPagamento) -> List[FinanceiroParcela]:
        ...

    @staticmethod
    def _montar(numeros_e_datas: Sequence[Tuple[int, date]], valor_total: float) -> List[FinanceiroParcela]:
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


def escolher_estrategia_de_parcelamento(forma: FormaPagamento) -> EstrategiaDeParcelamento:
    """Concentra num lugar so' o unico `if` que sobrou."""
    if forma.e_a_vista() or forma.qtde_parcela <= 1:
        return PagamentoAVista()
    return PagamentoAPrazo()
