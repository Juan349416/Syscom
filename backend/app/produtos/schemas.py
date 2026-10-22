# -*- coding: utf-8 -*-
"""app/produtos/schemas.py — entrada e saida do dominio Produto."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class ProdutoEntrada(BaseModel):
    nome: str
    categoria_id: int
    qtde_estoque: int = 0


class ProdutoSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    categoria_id: int
    preco_medio: float
    qtde_estoque: int
    valor_ultima_compra: float
    valor_ultima_venda: float
