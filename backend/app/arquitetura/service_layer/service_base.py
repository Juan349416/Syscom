"""PADRAO DE ARQUITETURA: Service Layer (Fowler).

A camada de servico e' a fronteira da aplicacao: UM metodo por caso de uso
(`registrar_venda`, `dar_baixa_em_parcela`...). E' o unico lugar que
ORQUESTRA varios objetos e abre/fecha a transacao (via Unit of Work).

    controller (HTTP)  ->  Service  ->  Repositorios / Entidades / UoW

- o controller so' traduz HTTP <-> chamada de metodo;
- o repositorio so' sabe consultar/gravar;
- a entidade guarda as regras que dizem respeito so' a ela;
- o Service combina tudo isso num caso de uso e decide quando commitar.

Tudo chega por INJECAO no construtor (uow, fabrica, publicador): o Service
nunca cria suas dependencias. Veja injecao_dependencia/providers.py.
"""
from __future__ import annotations

from typing import Optional

from app.arquitetura.unit_of_work.unidade_de_trabalho import UnidadeDeTrabalho
from app.criacionais.factory_method.fabrica_de_repositorios import FabricaDeRepositorios
from app.comportamentais.observer.eventos import Evento, PublicadorDeEventos


class ServiceBase:
    """O que todo Service precisa: a transacao, a fabrica de repositorios e
    o publicador de eventos."""

    def __init__(self, uow: UnidadeDeTrabalho, fabrica: FabricaDeRepositorios,
                 publicador: Optional[PublicadorDeEventos] = None) -> None:
        self.uow = uow
        self.fabrica = fabrica
        self.publicador = publicador or PublicadorDeEventos()

    def _anunciar(self, nome: str, **dados) -> None:
        """OBSERVER: o service so' anuncia; quem se inscreveu reage."""
        self.publicador.publicar(Evento(nome=nome, dados=dados))
