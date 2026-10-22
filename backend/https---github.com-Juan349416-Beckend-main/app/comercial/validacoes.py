"""PADRAO: Chain of Responsibility (GoF).

Antes, `registrar_venda` era um bloco de uns 30 ifs seguidos: cliente
existe? forma de pagamento existe? passou do limite de CPF? tem estoque?
Toda regra nova engordava o mesmo metodo.

Agora cada regra e' um elo da corrente, com uma responsabilidade so'. O
Service monta a corrente e diz "valide". Acrescentar "cliente negativado
nao compra a prazo" e' criar uma classe e encaixa-la na corrente.

Os elos conversam por um CONTEXTO -- um objeto que carrega o que ja foi
descoberto (ex.: os produtos ja buscados no banco), para nao consultar a
mesma coisa duas vezes.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List, Optional

from app.comercial.erros import (
    EstoqueInsuficienteError, LimiteVendasCpfError, NaoEncontradoError,
)
from app.comercial.fabricas import FabricaDeRepositorios
from app.comercial.models import Cliente, FormaPagamento, ItemVenda, Produto
from app.config import Configuracao


@dataclass
class ContextoDeVenda:
    """O "pedido" que percorre a corrente."""
    cliente_id: int
    itens: List[ItemVenda]
    forma_pagamento_id: int
    data_venda: date
    fabrica: FabricaDeRepositorios

    # preenchidos pelos elos, aproveitados depois pelo Service:
    cliente: Optional[Cliente] = None
    forma_pagamento: Optional[FormaPagamento] = None
    produtos: Dict[int, Produto] = field(default_factory=dict)


class ValidacaoDeVenda(ABC):
    def __init__(self) -> None:
        self._proxima: Optional["ValidacaoDeVenda"] = None

    def seguida_de(self, proxima: "ValidacaoDeVenda") -> "ValidacaoDeVenda":
        """Encaixa o proximo elo e devolve ELE, para poder encadear:
        a.seguida_de(b).seguida_de(c)"""
        self._proxima = proxima
        return proxima

    def validar(self, contexto: ContextoDeVenda) -> None:
        self._checar(contexto)          # a parte que cada elo implementa
        if self._proxima is not None:   # passa adiante
            self._proxima.validar(contexto)

    @abstractmethod
    def _checar(self, contexto: ContextoDeVenda) -> None:
        ...


class ClienteDeveExistir(ValidacaoDeVenda):
    def _checar(self, contexto):
        cliente = contexto.fabrica.clientes().buscar_por_id(contexto.cliente_id)
        if cliente is None:
            raise NaoEncontradoError("Cliente nao encontrado.")
        contexto.cliente = cliente


class FormaDePagamentoDeveExistir(ValidacaoDeVenda):
    def _checar(self, contexto):
        forma = contexto.fabrica.formas_pagamento().buscar_por_id(contexto.forma_pagamento_id)
        if forma is None:
            raise NaoEncontradoError("Forma de pagamento nao encontrada.")
        contexto.forma_pagamento = forma


class LimiteDeVendasPorCpf(ValidacaoDeVenda):
    """RNF-P004."""

    def _checar(self, contexto):
        limite = Configuracao().limite_vendas_por_cpf_no_mes
        ano_mes = contexto.data_venda.strftime("%Y-%m")
        quantidade = contexto.fabrica.clientes().contar_vendas_do_mes_por_cpf(
            contexto.cliente.cpf, ano_mes
        )
        if quantidade >= limite:
            raise LimiteVendasCpfError(
                f"Venda abortada: o CPF {contexto.cliente.cpf} ja tem {quantidade} "
                f"vendas neste mes (limite de {limite})."
            )


class ProdutosDevemExistir(ValidacaoDeVenda):
    def _checar(self, contexto):
        for item in contexto.itens:
            produto = contexto.fabrica.produtos().buscar_por_id(item.produto_id)
            if produto is None:
                raise NaoEncontradoError(f"Produto id={item.produto_id} nao encontrado.")
            contexto.produtos[item.produto_id] = produto


class EstoqueDeveSerSuficiente(ValidacaoDeVenda):
    """RNF-P003. Roda DEPOIS de ProdutosDevemExistir, e por isso ja encontra
    os produtos prontos no contexto."""

    def _checar(self, contexto):
        for item in contexto.itens:
            produto = contexto.produtos[item.produto_id]
            if not produto.pode_vender(item.quantidade):
                raise EstoqueInsuficienteError(
                    f"Estoque insuficiente para o produto '{produto.nome}' "
                    f"(estoque atual: {produto.qtde_estoque})."
                )


def montar_corrente_de_venda() -> ValidacaoDeVenda:
    """A ordem importa: quem depende do resultado do anterior vem depois."""
    primeiro = ClienteDeveExistir()
    (primeiro
     .seguida_de(FormaDePagamentoDeveExistir())
     .seguida_de(LimiteDeVendasPorCpf())
     .seguida_de(ProdutosDevemExistir())
     .seguida_de(EstoqueDeveSerSuficiente()))
    return primeiro
