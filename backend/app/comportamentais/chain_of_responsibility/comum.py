"""Contexto e elos que venda E compra compartilham."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List, Optional

from app.comportamentais.chain_of_responsibility.base import Elo
from app.criacionais.factory_method.fabrica_de_repositorios import FabricaDeRepositorios
from app.dominios.formas_pagamento.models import FormaPagamento
from app.dominios.produtos.models import Produto
from app.nucleo.erros import NaoEncontradoError


@dataclass(kw_only=True)
class ContextoDeOperacao:
    """O "pedido" que percorre a corrente."""
    fabrica: FabricaDeRepositorios
    itens: List
    forma_pagamento_id: int
    data: date

    # preenchidos pelos elos, aproveitados depois pelo Service:
    forma_pagamento: Optional[FormaPagamento] = None
    produtos: Dict[int, Produto] = field(default_factory=dict)


class FormaDePagamentoDeveExistir(Elo[ContextoDeOperacao]):
    def _checar(self, contexto):
        forma = contexto.fabrica.formas_pagamento().buscar_por_id(contexto.forma_pagamento_id)
        if forma is None:
            raise NaoEncontradoError("Forma de pagamento nao encontrada.")
        contexto.forma_pagamento = forma


class ProdutosDevemExistir(Elo[ContextoDeOperacao]):
    def _checar(self, contexto):
        for item in contexto.itens:
            produto = contexto.fabrica.produtos().buscar_por_id(item.produto_id)
            if produto is None:
                raise NaoEncontradoError(f"Produto id={item.produto_id} nao encontrado.")
            contexto.produtos[item.produto_id] = produto
