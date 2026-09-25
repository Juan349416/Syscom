# -*- coding: utf-8 -*-
"""app/produtos/service.py — o cadastro de Produto (RF001-RF005)."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.nucleo.erros import NaoEncontradoError
from app.produtos.models import Produto
from app.produtos.repository import ProdutoRepositorio


class ProdutoService:

    def __init__(self, db: Session, repositorio: ProdutoRepositorio):
        self.db = db
        self.repositorio = repositorio

    def criar(self, entidade: Produto) -> Produto:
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
