# -*- coding: utf-8 -*-
"""
app/nucleo/repository_base.py

Fica em `nucleo` pelo mesmo motivo de erros.py: e um pedacinho de
infraestrutura (o CRUD generico do padrao Repository) reaproveitado por
TODOS os dominios, e nao uma regra de um dominio especifico. Cada
dominio (categorias/repository.py, produtos/repository.py...) so
declara `classe_entidade = <Entidade>` e ganha adicionar/buscar/listar/
excluir de graca - sem precisar repetir esse SQLAlchemy em cada pasta.
"""

from __future__ import annotations

from typing import Generic, List, Optional, Type, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

T = TypeVar("T")


class RepositorioBase(Generic[T]):
    """Repository generico: cobre o CRUD que se repete em toda entidade
    simples. Os repositorios recebem a `Session` de fora (injetada nos
    controllers via `Depends(get_db)`) - nunca abrem conexao sozinhos,
    e nunca dao commit (quem decide quando commitar e o Service, que e
    quem sabe se o caso de uso inteiro deu certo)."""

    classe_entidade: Type[T]

    def __init__(self, db: Session):
        self.db = db

    def adicionar(self, entidade: T) -> T:
        self.db.add(entidade)
        self.db.flush()  # garante que o id foi gerado, sem precisar commitar ainda
        return entidade

    def buscar_por_id(self, id_: int) -> Optional[T]:
        return self.db.get(self.classe_entidade, id_)

    def listar_todos(self) -> List[T]:
        return list(self.db.scalars(select(self.classe_entidade)))

    def excluir(self, id_: int) -> None:
        entidade = self.buscar_por_id(id_)
        if entidade is not None:
            self.db.delete(entidade)
