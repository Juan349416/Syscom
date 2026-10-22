"""PADRAO: Observer (e mais um Singleton no publicador).

Problema: depois de registrar uma venda o sistema precisa gravar log
(RNF-S002), avisar sobre estoque baixo, e amanha talvez mandar e-mail ou
atualizar um painel. Se o VendaService chamasse tudo isso na mao, ele
cresceria para sempre e passaria a depender de coisas que nao sao
responsabilidade dele.

Com Observer o service so' ANUNCIA que algo aconteceu
(`publicador.publicar(Evento(...))`). Quem se interessa se inscreve.
Acrescentar um novo comportamento vira "criar um Assinante e inscrever",
sem tocar em uma linha do service (principio Aberto/Fechado).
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
    """O "sujeito observado". Singleton, para que o assinante inscrito na
    subida da aplicacao seja visto por qualquer service depois."""

    _instancia: "PublicadorDeEventos | None" = None

    def __new__(cls) -> "PublicadorDeEventos":
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._assinantes = {}
        return cls._instancia

    def inscrever(self, nome_do_evento: str, assinante: Assinante) -> None:
        self._assinantes.setdefault(nome_do_evento, []).append(assinante)

    def publicar(self, evento: Evento) -> None:
        for assinante in self._assinantes.get(evento.nome, []):
            try:
                assinante.notificar(evento)
            except Exception:  # um assinante quebrado nao pode derrubar a venda
                log.exception("Assinante falhou ao tratar %s", evento.nome)

    def limpar(self) -> None:
        self._assinantes: Dict[str, List[Assinante]] = {}


# --- assinantes concretos ---------------------------------------------------

class AssinanteDeLog(Assinante):
    """RNF-S002: registra em siscom.log tudo o que o dominio anuncia."""

    def notificar(self, evento: Evento) -> None:
        log.info("%s %s", evento.nome, evento.dados)


class AssinanteDeEstoqueBaixo(Assinante):
    """Avisa quando uma venda deixou algum produto com pouco estoque.
    Repare que o VendaService nao sabe que esta regra existe."""

    def __init__(self, minimo: int = 5) -> None:
        self.minimo = minimo

    def notificar(self, evento: Evento) -> None:
        for produto in evento.dados.get("produtos_afetados", []):
            if produto.qtde_estoque <= self.minimo:
                log.warning(
                    "ALERTA: produto '%s' ficou com %s unidades em estoque.",
                    produto.nome, produto.qtde_estoque,
                )


def registrar_assinantes_padrao() -> PublicadorDeEventos:
    """Chamado uma vez, na subida da aplicacao (app/main.py)."""
    publicador = PublicadorDeEventos()
    publicador.limpar()
    log_geral = AssinanteDeLog()
    for nome in (VENDA_REGISTRADA, COMPRA_REGISTRADA, PARCELA_BAIXADA, USUARIO_LOGADO):
        publicador.inscrever(nome, log_geral)
    publicador.inscrever(VENDA_REGISTRADA, AssinanteDeEstoqueBaixo())
    return publicador
