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

from datetime import date
from typing import Generic, List, Optional, Tuple, Type, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

T = TypeVar("T")


def intervalo_do_mes(ano_mes: str) -> Tuple[date, date]:
    """"AAAA-MM" -> (primeiro dia do mes, primeiro dia do mes seguinte).

    Filtrar por `data >= inicio AND data < fim` funciona igual em SQLite e
    PostgreSQL (e ainda aproveita indice), ao contrario de `strftime`, que so'
    existe no SQLite."""
    ano, mes = (int(parte) for parte in ano_mes.split("-"))
    inicio = date(ano, mes, 1)
    fim = date(ano + 1, 1, 1) if mes == 12 else date(ano, mes + 1, 1)
    return inicio, fim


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
