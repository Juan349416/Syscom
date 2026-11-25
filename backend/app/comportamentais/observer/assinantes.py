"""Os observadores concretos do SisCom + o ponto onde eles sao inscritos."""
from __future__ import annotations

import logging

from app.comportamentais.observer.eventos import (
    Assinante, Evento, PublicadorDeEventos, TODOS_OS_EVENTOS, VENDA_REGISTRADA,
)

log = logging.getLogger("siscom.eventos")


class AssinanteDeLog(Assinante):
    """RNF-S002: registra em siscom.log tudo o que o dominio anuncia."""

    def notificar(self, evento: Evento) -> None:
        # `produtos_afetados` e' lista de entidades: nao polui o log com elas.
        dados = {k: v for k, v in evento.dados.items() if k != "produtos_afetados"}
        log.info("%s %s", evento.nome, dados)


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
    for nome in TODOS_OS_EVENTOS:
        publicador.inscrever(nome, log_geral)
    publicador.inscrever(VENDA_REGISTRADA, AssinanteDeEstoqueBaixo())
    return publicador
