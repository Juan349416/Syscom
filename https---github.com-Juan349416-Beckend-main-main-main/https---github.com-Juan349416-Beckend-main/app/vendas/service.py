# -*- coding: utf-8 -*-
"""
app/vendas/service.py

RF006 / RF010: registra uma venda completa, validando estoque
(RNF-P003) e limite de vendas por CPF (RNF-P004) antes de gravar
qualquer coisa. Depende dos repositorios de produtos, clientes,
formas_pagamento e financeiro.
"""

from __future__ import annotations

from datetime import date
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from app.nucleo.erros import EstoqueInsuficienteError, LimiteVendasCpfError, NaoEncontradoError
from app.clientes.repository import ClienteRepositorio
from app.financeiro.models import RECEBER, Financeiro
from app.financeiro.repository import FinanceiroRepositorio
from app.formas_pagamento.repository import FormaPagamentoRepositorio
from app.produtos.models import Produto
from app.produtos.repository import ProdutoRepositorio
from app.vendas.models import ItemVenda, Venda
from app.vendas.repository import VendaRepositorio


class VendaService:

    LIMITE_VENDAS_POR_CPF_NO_MES = 3  # RNF-P004

    def __init__(self, db: Session, vendas: VendaRepositorio, produtos: ProdutoRepositorio,
                 clientes: ClienteRepositorio, formas_pagamento: FormaPagamentoRepositorio,
                 financeiros: FinanceiroRepositorio):
        self.db = db
        self.vendas = vendas
        self.produtos = produtos
        self.clientes = clientes
        self.formas_pagamento = formas_pagamento
        self.financeiros = financeiros

    def registrar_venda(self, cliente_id: int, itens: List[ItemVenda],
                         forma_pagamento_id: int, data_venda: Optional[date] = None) -> Venda:
        data_venda = data_venda or date.today()

        cliente = self.clientes.buscar_por_id(cliente_id)
        if cliente is None:
            raise NaoEncontradoError("Cliente nao encontrado.")

        forma_pagamento = self.formas_pagamento.buscar_por_id(forma_pagamento_id)
        if forma_pagamento is None:
            raise NaoEncontradoError("Forma de pagamento nao encontrada.")

        # RNF-P004
        ano_mes = data_venda.strftime("%Y-%m")
        qtde_vendas_no_mes = self.vendas.contar_vendas_do_mes_por_cpf(cliente.cpf, ano_mes)
        if qtde_vendas_no_mes >= self.LIMITE_VENDAS_POR_CPF_NO_MES:
            raise LimiteVendasCpfError(
                f"Venda abortada: o CPF {cliente.cpf} ja tem {qtde_vendas_no_mes} "
                f"vendas neste mes (limite de {self.LIMITE_VENDAS_POR_CPF_NO_MES})."
            )

        # RNF-P003: confere estoque de cada item ANTES de gravar qualquer coisa.
        produtos_por_id: Dict[int, Produto] = {}
        for item in itens:
            produto = self.produtos.buscar_por_id(item.produto_id)
            if produto is None:
                raise NaoEncontradoError(f"Produto id={item.produto_id} nao encontrado.")
            if not produto.pode_vender(item.quantidade):
                raise EstoqueInsuficienteError(
                    f"Estoque insuficiente para o produto '{produto.nome}' "
                    f"(estoque atual: {produto.qtde_estoque})."
                )
            produtos_por_id[item.produto_id] = produto

        venda = Venda(cliente_id=cliente_id, data_venda=data_venda, itens=itens)
        self.vendas.adicionar(venda)

        for item in itens:
            # RNF-P001 / RNF-P005
            produtos_por_id[item.produto_id].registrar_venda(item.quantidade, item.valor_unitario)

        # RF010 / RNF-P009 / RNF-P010 / RNF-P011
        financeiro = Financeiro.gerar(
            data_conta=data_venda, pagar_ou_receber=RECEBER, forma_pagamento=forma_pagamento,
            valor_total=venda.valor_total, venda_id=venda.id,
        )
        self.financeiros.adicionar(financeiro)

        self.db.commit()
        return venda
