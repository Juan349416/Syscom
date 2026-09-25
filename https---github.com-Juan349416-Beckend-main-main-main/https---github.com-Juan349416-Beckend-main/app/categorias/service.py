# -*- coding: utf-8 -*-
"""
app/categorias/service.py

O caso de uso do dominio Categoria: um cadastro simples (criar, buscar,
listar, excluir - RF001-RF004). A "regra de negocio" e trivial (so
gravar e ler), mas o Service ainda existe para nao deixar o controller
falando direto com o repositorio nem decidindo quando commitar.
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.nucleo.erros import NaoEncontradoError
from app.categorias.models import Categoria
from app.categorias.repository import CategoriaRepositorio


class CategoriaService:

    def __init__(self, db: Session, repositorio: CategoriaRepositorio):
        self.db = db
        self.repositorio = repositorio

    def criar(self, entidade: Categoria) -> Categoria:
        self.repositorio.adicionar(entidade)
        self.db.commit()
        return entidade

    def buscar(self, id_: int) -> Categoria:
        entidade = self.repositorio.buscar_por_id(id_)
        if entidade is None:
            raise NaoEncontradoError(f"Categoria id={id_} nao encontrado(a).")
        return entidade

    def listar(self) -> list[Categoria]:
        return self.repositorio.listar_todos()

    def excluir(self, id_: int) -> None:
        self.repositorio.excluir(id_)
        self.db.commit()
