# -*- coding: utf-8 -*-
"""
app/dominios/compras/service.py

RF007 / RF009: registra uma compra completa (compra + itens + estoque +
financeiro) numa unica transacao.

Cada padrao aparece num passo so':
  1. CHAIN OF RESPONSIBILITY valida fornecedor, forma de pagamento e produtos;
  2. UNIT OF WORK abre a transacao (commit ou rollback, nunca meio-termo);
  3. a entidade Produto sabe reagir a uma compra (estoque e preco medio);
  4. FACTORY METHOD (`CriadorDeContaAPagar`) monta a conta a pagar - e a
     STRATEGY de parcelamento calcula as parcelas;
  5. OBSERVER: o service so' anuncia `compra.registrada`.
"""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from app.arquitetura.service_layer.service_base import ServiceBase
from app.comportamentais.chain_of_responsibility.compra import ContextoDeCompra, montar_corrente_de_compra
from app.comportamentais.observer.eventos import COMPRA_REGISTRADA
from app.criacionais.factory_method.criador_de_conta import CriadorDeConta, CriadorDeContaAPagar
from app.dominios.compras.models import Compra, ItemCompra


class CompraService(ServiceBase):

    def __init__(self, uow, fabrica, publicador=None, criador_de_conta: Optional[CriadorDeConta] = None):
        super().__init__(uow, fabrica, publicador)
        self.criador_de_conta = criador_de_conta or CriadorDeContaAPagar()

    def registrar_compra(self, fornecedor_id: int, itens: List[ItemCompra],
                         forma_pagamento_id: int, data_compra: Optional[date] = None) -> Compra:
        data_compra = data_compra or date.today()

        contexto = ContextoDeCompra(
            fabrica=self.fabrica, itens=itens, forma_pagamento_id=forma_pagamento_id,
            data=data_compra, fornecedor_id=fornecedor_id,
        )
        montar_corrente_de_compra().validar(contexto)

        with self.uow:
            compra = Compra(fornecedor_id=fornecedor_id, data_compra=data_compra, itens=itens)
            self.fabrica.compras().adicionar(compra)

            for item in itens:
                # RNF-P002 / RNF-P006 / RNF-P007: a propria entidade sabe reagir a compra.
                contexto.produtos[item.produto_id].registrar_compra(item.quantidade, item.valor_unitario)

            # RF009 / RNF-P009 / RNF-P010 / RNF-P011
            conta = self.criador_de_conta.criar(
                data_compra, contexto.forma_pagamento, compra.valor_total, compra.id)
            self.fabrica.financeiros().adicionar(conta)

        self._anunciar(COMPRA_REGISTRADA, compra_id=compra.id, valor=compra.valor_total,
                       fornecedor_id=fornecedor_id, produtos_afetados=list(contexto.produtos.values()))
        return compra
