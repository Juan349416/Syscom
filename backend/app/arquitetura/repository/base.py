# -*- coding: utf-8 -*-
"""PADRAO DE ARQUITETURA: Repository (Fowler).

O resto do sistema trata uma tabela como se fosse uma COLECAO de objetos:
`repositorio.adicionar(produto)`, `repositorio.buscar_por_id(3)`. Quem usa
nao escreve SQL e nao sabe se por tras ha PostgreSQL, SQLite ou uma lista
em memoria.

Duas camadas, de proposito:

- `Repositorio`            -> a INTERFACE (o contrato). Services e fabricas
                              dependem dela, nao do SQLAlchemy.
- `RepositorioSQLAlchemy`  -> a implementacao concreta, que cada dominio
                              especializa (`ProdutoRepositorio`, ...).

Regra de ouro: repositorio NUNCA da commit. Quem decide o fim da transacao
e a Unidade de Trabalho (app/arquitetura/unit_of_work).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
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


class Repositorio(ABC, Generic[T]):
    """O contrato de uma colecao persistente de entidades."""

    @abstractmethod
    def adicionar(self, entidade: T) -> T: ...

    @abstractmethod
    def buscar_por_id(self, id_: int) -> Optional[T]: ...

    @abstractmethod
    def listar_todos(self) -> List[T]: ...

    @abstractmethod
    def excluir(self, id_: int) -> None: ...


class RepositorioSQLAlchemy(Repositorio[T]):
    """CRUD generico sobre uma `Session`. Cada dominio so' declara
    `classe_entidade = <Entidade>` e ganha as quatro operacoes de graca."""

    classe_entidade: Type[T]

    def __init__(self, db: Session) -> None:
        self.db = db

    def adicionar(self, entidade: T) -> T:
        self.db.add(entidade)
        self.db.flush()  # gera o id sem commitar: o commit e' da Unidade de Trabalho
        return entidade

    def buscar_por_id(self, id_: int) -> Optional[T]:
        return self.db.get(self.classe_entidade, id_)

    def listar_todos(self) -> List[T]:
        return list(self.db.scalars(select(self.classe_entidade)))

    def excluir(self, id_: int) -> None:
        entidade = self.buscar_por_id(id_)
        if entidade is not None:
            self.db.delete(entidade)
