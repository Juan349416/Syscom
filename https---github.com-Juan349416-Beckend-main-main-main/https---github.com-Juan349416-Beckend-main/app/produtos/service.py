# -*- coding: utf-8 -*-
"""app/produtos/service.py — o cadastro de Produto (RF001-RF005)."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.categorias.models import Categoria
from app.nucleo.erros import NaoEncontradoError
from app.produtos.models import Produto
from app.produtos.repository import ProdutoRepositorio


class ProdutoService:

    def __init__(self, db: Session, repositorio: ProdutoRepositorio):
        self.db = db
        self.repositorio = repositorio

    def criar(self, entidade: Produto) -> Produto:
        # RF005: produto so' existe com categoria valida. Checar aqui (e nao
        # confiar na FK do banco) devolve 404 limpo em qualquer SGBD -- o
        # PostgreSQL imporia a FK com um erro 500; o SQLite nem a impoe.
        if self.db.get(Categoria, entidade.categoria_id) is None:
            raise NaoEncontradoError(f"Categoria id={entidade.categoria_id} nao encontrada.")
        self.repositorio.adicionar(entidade)
        self.db.commit()
        return entidade

    def buscar(self, id_: int) -> Produto:
        entidade = self.repositorio.buscar_por_id(id_)
        if entidade is None:
            raise NaoEncontradoError(f"Produto id={id_} nao encontrado.")
        return entidade

    def listar(self) -> list[Produto]:
        return self.repositorio.listar_todos()

    def excluir(self, id_: int) -> None:
        self.repositorio.excluir(id_)
        self.db.commit()
