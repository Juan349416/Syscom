"""PADRAO COMPORTAMENTAL: Observer (GoF) - o publicador e a interface.

Problema: depois de registrar uma venda o sistema precisa gravar log
(RNF-S002), avisar sobre estoque baixo e, amanha, talvez mandar e-mail ou
atualizar um painel. Se o VendaService chamasse tudo isso na mao, ele
cresceria para sempre e passaria a depender de coisas que nao sao
responsabilidade dele.

Com Observer o service so' ANUNCIA que algo aconteceu
(`publicador.publicar(Evento(...))`). Quem se interessa se inscreve.
Acrescentar um comportamento novo vira "criar um Assinante e inscrever",
sem tocar em uma linha do service (principio Aberto/Fechado).

O publicador e' um Singleton: o assinante inscrito na subida da aplicacao
(app/main.py) precisa ser visto por qualquer service depois.
"""
from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List

log = logging.getLogger("siscom.eventos")

# Nomes dos eventos, centralizados para ninguem errar a string.
VENDA_REGISTRADA = "venda.registrada"
COMPRA_REGISTRADA = "compra.registrada"
PARCELA_BAIXADA = "parcela.baixada"
USUARIO_LOGADO = "usuario.logado"
USUARIO_CADASTRADO = "usuario.cadastrado"

TODOS_OS_EVENTOS = (VENDA_REGISTRADA, COMPRA_REGISTRADA, PARCELA_BAIXADA,
                    USUARIO_LOGADO, USUARIO_CADASTRADO)


@dataclass
class Evento:
    nome: str
    dados: Dict[str, Any] = field(default_factory=dict)


class Assinante(ABC):
    """A interface do observador. Todo interessado implementa `notificar`."""

    @abstractmethod
    def notificar(self, evento: Evento) -> None:
        ...


class PublicadorDeEventos:
    """O "sujeito observado" (Subject)."""

    _instancia: "PublicadorDeEventos | None" = None

    def __new__(cls) -> "PublicadorDeEventos":
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._assinantes = {}
        return cls._instancia

    def inscrever(self, nome_do_evento: str, assinante: Assinante) -> None:
        self._assinantes.setdefault(nome_do_evento, []).append(assinante)

    def cancelar(self, nome_do_evento: str, assinante: Assinante) -> None:
        if assinante in self._assinantes.get(nome_do_evento, []):
            self._assinantes[nome_do_evento].remove(assinante)

    def publicar(self, evento: Evento) -> None:
        for assinante in list(self._assinantes.get(evento.nome, [])):
            try:
                assinante.notificar(evento)
            except Exception:  # um assinante quebrado nao pode derrubar a venda
                log.exception("Assinante falhou ao tratar %s", evento.nome)

    def limpar(self) -> None:
        self._assinantes: Dict[str, List[Assinante]] = {}
