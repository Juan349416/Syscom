# -*- coding: utf-8 -*-
"""
app/dominios/vendas/service.py

RF006 / RF010: registra uma venda completa, validando estoque (RNF-P003)
e limite de vendas por CPF (RNF-P004) ANTES de gravar qualquer coisa.

  1. CHAIN OF RESPONSIBILITY: nenhuma regra escrita aqui dentro - cada uma e'
     um elo (comportamentais/chain_of_responsibility/venda.py);
  2. UNIT OF WORK: venda, itens, estoque e conta a receber entram juntos ou
     nao entram;
  3. FACTORY METHOD + STRATEGY: `CriadorDeContaAReceber` monta a conta e as
     parcelas;
  4. OBSERVER: anuncia `venda.registrada`; log e alerta de estoque baixo
     reagem sem que este service saiba que existem.
"""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from app.arquitetura.service_layer.service_base import ServiceBase
from app.comportamentais.chain_of_responsibility.venda import ContextoDeVenda, montar_corrente_de_venda
from app.comportamentais.observer.eventos import VENDA_REGISTRADA
from app.criacionais.factory_method.criador_de_conta import CriadorDeConta, CriadorDeContaAReceber
from app.dominios.vendas.models import ItemVenda, Venda


class VendaService(ServiceBase):

    def __init__(self, uow, fabrica, publicador=None, criador_de_conta: Optional[CriadorDeConta] = None):
        super().__init__(uow, fabrica, publicador)
        self.criador_de_conta = criador_de_conta or CriadorDeContaAReceber()

    def registrar_venda(self, cliente_id: int, itens: List[ItemVenda],
                        forma_pagamento_id: int, data_venda: Optional[date] = None) -> Venda:
        data_venda = data_venda or date.today()

        contexto = ContextoDeVenda(
            fabrica=self.fabrica, itens=itens, forma_pagamento_id=forma_pagamento_id,
            data=data_venda, cliente_id=cliente_id,
        )
        montar_corrente_de_venda().validar(contexto)

        with self.uow:
            venda = Venda(cliente_id=cliente_id, data_venda=data_venda, itens=itens)
            self.fabrica.vendas().adicionar(venda)

            for item in itens:
                # RNF-P001 / RNF-P005
                contexto.produtos[item.produto_id].registrar_venda(item.quantidade, item.valor_unitario)

            # RF010 / RNF-P009 / RNF-P010 / RNF-P011
            conta = self.criador_de_conta.criar(
                data_venda, contexto.forma_pagamento, venda.valor_total, venda.id)
            self.fabrica.financeiros().adicionar(conta)

        self._anunciar(VENDA_REGISTRADA, venda_id=venda.id, valor=venda.valor_total,
                       cliente_id=cliente_id, produtos_afetados=list(contexto.produtos.values()))
        return venda
