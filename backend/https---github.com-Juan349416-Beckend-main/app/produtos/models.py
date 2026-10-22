# -*- coding: utf-8 -*-
"""
app/produtos/models.py

A entidade Produto - dataclass pura, com as pequenas regras que dizem
respeito so a ela mesma (RNF-P001/P002/P003/P005/P006/P007): estoque e
preco medio reagem sozinhos quando o produto e vendido ou comprado.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Produto:
    nome: str
    categoria_id: int
    preco_medio: float = 0.0
    qtde_estoque: int = 0
    valor_ultima_compra: float = 0.0
    valor_ultima_venda: float = 0.0
    id: Optional[int] = None

    def pode_vender(self, quantidade: int) -> bool:
        """RNF-P003: nao pode vender se o estoque ficaria abaixo de zero."""
        return self.qtde_estoque >= quantidade and self.qtde_estoque >= 1

    def registrar_venda(self, quantidade: int, valor_unitario: float) -> None:
        """RNF-P001 / RNF-P005."""
        self.qtde_estoque -= quantidade
        self.valor_ultima_venda = valor_unitario

    def registrar_compra(self, quantidade: int, valor_unitario: float) -> None:
        """RNF-P002 / RNF-P006 / RNF-P007 (media entre o preco medio atual e o novo)."""
        self.qtde_estoque += quantidade
        self.valor_ultima_compra = valor_unitario
        self.preco_medio = round(
            (self.preco_medio + valor_unitario) / 2 if self.preco_medio else valor_unitario, 2
        )
