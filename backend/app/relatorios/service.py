# -*- coding: utf-8 -*-
"""
app/relatorios/service.py

RF012 / RF013: relatorios de venda e compra, com filtros. Este dominio
nao tem entidade propria - so combina os repositorios de vendas e
compras, que ja sabem filtrar por periodo/cliente/fornecedor.
"""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from app.compras.models import Compra
from app.compras.repository import CompraRepositorio
from app.vendas.models import Venda
from app.vendas.repository import VendaRepositorio


class RelatorioService:

    def __init__(self, vendas: VendaRepositorio, compras: CompraRepositorio):
        self.vendas = vendas
        self.compras = compras

    def relatorio_vendas(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
                          cliente_id: Optional[int] = None) -> List[Venda]:
        return self.vendas.listar(data_inicio, data_fim, cliente_id)

    def relatorio_compras(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
                           fornecedor_id: Optional[int] = None) -> List[Compra]:
        return self.compras.listar(data_inicio, data_fim, fornecedor_id)
