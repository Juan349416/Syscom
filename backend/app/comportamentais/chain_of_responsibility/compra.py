"""A corrente de validacao da COMPRA (RF007): reaproveita os elos comuns."""
from __future__ import annotations

from dataclasses import dataclass

from app.comportamentais.chain_of_responsibility.base import Elo, encadear
from app.comportamentais.chain_of_responsibility.comum import (
    ContextoDeOperacao, FormaDePagamentoDeveExistir, ProdutosDevemExistir,
)
from app.nucleo.erros import NaoEncontradoError


@dataclass(kw_only=True)
class ContextoDeCompra(ContextoDeOperacao):
    fornecedor_id: int


class FornecedorDeveExistir(Elo[ContextoDeCompra]):
    def _checar(self, contexto):
        if contexto.fabrica.fornecedores().buscar_por_id(contexto.fornecedor_id) is None:
            raise NaoEncontradoError("Fornecedor nao encontrado.")


def montar_corrente_de_compra() -> Elo:
    return encadear(
        FornecedorDeveExistir(),
        FormaDePagamentoDeveExistir(),
        ProdutosDevemExistir(),
    )
