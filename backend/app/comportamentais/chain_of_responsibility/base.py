"""PADRAO COMPORTAMENTAL: Chain of Responsibility (GoF) - a mecanica.

Antes, `registrar_venda` era um bloco de uns 30 ifs seguidos: cliente
existe? forma de pagamento existe? passou do limite de CPF? tem estoque?
Toda regra nova engordava o mesmo metodo.

Agora cada regra e' um ELO da corrente, com uma responsabilidade so'. O
Service monta a corrente e diz "valide". Cada elo ou recusa (levanta um
erro de dominio) ou passa o contexto adiante. Acrescentar "cliente
negativado nao compra a prazo" e' criar uma classe e encaixa-la.

Os elos conversam por um CONTEXTO: um objeto que carrega o que ja foi
descoberto (ex.: os produtos ja buscados), para nao consultar duas vezes.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, Optional, TypeVar

C = TypeVar("C")


class Elo(ABC, Generic[C]):
    def __init__(self) -> None:
        self._proximo: Optional["Elo[C]"] = None

    def seguido_de(self, proximo: "Elo[C]") -> "Elo[C]":
        """Encaixa o proximo elo e devolve ELE, para poder encadear:
        a.seguido_de(b).seguido_de(c)"""
        self._proximo = proximo
        return proximo

    def validar(self, contexto: C) -> None:
        self._checar(contexto)           # a parte que cada elo implementa
        if self._proximo is not None:    # passa adiante
            self._proximo.validar(contexto)

    @abstractmethod
    def _checar(self, contexto: C) -> None:
        ...


def encadear(*elos: Elo) -> Elo:
    """Liga os elos na ordem dada e devolve o primeiro."""
    for atual, proximo in zip(elos, elos[1:]):
        atual.seguido_de(proximo)
    return elos[0]
