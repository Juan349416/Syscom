"""A corrente de validacao da VENDA (RF006 / RNF-P003 / RNF-P004)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.comportamentais.chain_of_responsibility.base import Elo, encadear
from app.comportamentais.chain_of_responsibility.comum import (
    ContextoDeOperacao, FormaDePagamentoDeveExistir, ProdutosDevemExistir,
)
from app.config import Configuracao
from app.dominios.clientes.models import Cliente
from app.nucleo.erros import EstoqueInsuficienteError, LimiteVendasCpfError, NaoEncontradoError


@dataclass(kw_only=True)
class ContextoDeVenda(ContextoDeOperacao):
    cliente_id: int
    cliente: Optional[Cliente] = None


class ClienteDeveExistir(Elo[ContextoDeVenda]):
    def _checar(self, contexto):
        cliente = contexto.fabrica.clientes().buscar_por_id(contexto.cliente_id)
        if cliente is None:
            raise NaoEncontradoError("Cliente nao encontrado.")
        contexto.cliente = cliente


class LimiteDeVendasPorCpf(Elo[ContextoDeVenda]):
    """RNF-P004."""

    def _checar(self, contexto):
        limite = Configuracao().limite_vendas_por_cpf_no_mes
        ano_mes = contexto.data.strftime("%Y-%m")
        quantidade = contexto.fabrica.vendas().contar_vendas_do_mes_por_cpf(
            contexto.cliente.cpf, ano_mes)
        if quantidade >= limite:
            raise LimiteVendasCpfError(
                f"Venda abortada: o CPF {contexto.cliente.cpf} ja tem {quantidade} "
                f"vendas neste mes (limite de {limite})."
            )


class EstoqueDeveSerSuficiente(Elo[ContextoDeVenda]):
    """RNF-P003. Roda DEPOIS de ProdutosDevemExistir e por isso ja encontra
    os produtos prontos no contexto."""

    def _checar(self, contexto):
        for item in contexto.itens:
            produto = contexto.produtos[item.produto_id]
            if not produto.pode_vender(item.quantidade):
                raise EstoqueInsuficienteError(
                    f"Estoque insuficiente para o produto '{produto.nome}' "
                    f"(estoque atual: {produto.qtde_estoque})."
                )


def montar_corrente_de_venda() -> Elo:
    """A ordem importa: quem depende do resultado do anterior vem depois."""
    return encadear(
        ClienteDeveExistir(),
        FormaDePagamentoDeveExistir(),
        LimiteDeVendasPorCpf(),
        ProdutosDevemExistir(),
        EstoqueDeveSerSuficiente(),
    )
