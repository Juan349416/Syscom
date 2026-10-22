# -*- coding: utf-8 -*-
"""
app/compras/service.py

RF007 / RF009: registra uma compra completa (compra + itens + estoque +
financeiro) numa unica transacao. Depende dos repositorios de produtos,
fornecedores, formas_pagamento e financeiro - uma compra sempre mexe
nesses quatro dominios ao mesmo tempo.
"""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from sqlalchemy.orm import Session

from app.nucleo.erros import NaoEncontradoError
from app.compras.models import Compra, ItemCompra
from app.compras.repository import CompraRepositorio
from app.financeiro.models import PAGAR, Financeiro
from app.financeiro.repository import FinanceiroRepositorio
from app.fornecedores.repository import FornecedorRepositorio
from app.formas_pagamento.repository import FormaPagamentoRepositorio
from app.produtos.repository import ProdutoRepositorio


class CompraService:

    def __init__(self, db: Session, compras: CompraRepositorio, produtos: ProdutoRepositorio,
                 fornecedores: FornecedorRepositorio, formas_pagamento: FormaPagamentoRepositorio,
                 financeiros: FinanceiroRepositorio):
        self.db = db
        self.compras = compras
        self.produtos = produtos
        self.fornecedores = fornecedores
        self.formas_pagamento = formas_pagamento
        self.financeiros = financeiros

    def registrar_compra(self, fornecedor_id: int, itens: List[ItemCompra],
                          forma_pagamento_id: int, data_compra: Optional[date] = None) -> Compra:
        data_compra = data_compra or date.today()

        if self.fornecedores.buscar_por_id(fornecedor_id) is None:
            raise NaoEncontradoError("Fornecedor nao encontrado.")

        forma_pagamento = self.formas_pagamento.buscar_por_id(forma_pagamento_id)
        if forma_pagamento is None:
            raise NaoEncontradoError("Forma de pagamento nao encontrada.")

        compra = Compra(fornecedor_id=fornecedor_id, data_compra=data_compra, itens=itens)
        self.compras.adicionar(compra)

        for item in itens:
            produto = self.produtos.buscar_por_id(item.produto_id)
            if produto is None:
                raise NaoEncontradoError(f"Produto id={item.produto_id} nao encontrado.")
            # RNF-P002 / RNF-P006 / RNF-P007: a propria entidade Produto
            # sabe como reagir a uma compra.
            produto.registrar_compra(item.quantidade, item.valor_unitario)

        # RF009 / RNF-P009 / RNF-P010 / RNF-P011
        financeiro = Financeiro.gerar(
            data_conta=data_compra, pagar_ou_receber=PAGAR, forma_pagamento=forma_pagamento,
            valor_total=compra.valor_total, compra_id=compra.id,
        )
        self.financeiros.adicionar(financeiro)

        self.db.commit()
        return compra
