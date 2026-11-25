# -*- coding: utf-8 -*-
"""
app/vendas/repository.py

As consultas do dominio Venda (RF012), inclusive
`contar_vendas_do_mes_por_cpf` (RNF-P004) - fica aqui, e nao em
clientes/repository.py, porque "quantas vendas esse CPF fez" e uma
pergunta sobre VENDAS, nao sobre o cadastro de cliente. Por isso este
dominio depende de clientes.models.Cliente (para o JOIN), mas o
dominio clientes nao precisa saber que vendas existe.
"""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from sqlalchemy import func, select

from app.arquitetura.repository.base import RepositorioSQLAlchemy, intervalo_do_mes
from app.dominios.clientes.models import Cliente
from app.dominios.vendas.models import Venda


class VendaRepositorio(RepositorioSQLAlchemy):
    classe_entidade = Venda

    def listar(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
               cliente_id: Optional[int] = None) -> List[Venda]:
        """RF012: relatorio de vendas com filtro de periodo e/ou cliente."""
        stmt = select(Venda)
        if data_inicio:
            stmt = stmt.where(Venda.data_venda >= data_inicio)
        if data_fim:
            stmt = stmt.where(Venda.data_venda <= data_fim)
        if cliente_id:
            stmt = stmt.where(Venda.cliente_id == cliente_id)
        vendas = list(self.db.scalars(stmt))
        for venda in vendas:
            _ = venda.itens  # forca carregar os itens antes de devolver
        return vendas

    def contar_vendas_do_mes_por_cpf(self, cpf: str, ano_mes: str) -> int:
        """RNF-P004: quantas vendas esse CPF ja fez no mes (formato "AAAA-MM")."""
        inicio, fim = intervalo_do_mes(ano_mes)
        stmt = (
            select(func.count(Venda.id))
            .select_from(Venda)
            .join(Cliente, Cliente.id == Venda.cliente_id)
            .where(Cliente.cpf == cpf, Venda.data_venda >= inicio, Venda.data_venda < fim)
        )
        return self.db.execute(stmt).scalar_one()
