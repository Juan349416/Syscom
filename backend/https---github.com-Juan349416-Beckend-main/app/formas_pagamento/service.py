# -*- coding: utf-8 -*-
"""app/formas_pagamento/service.py — o cadastro de FormaPagamento."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.nucleo.erros import NaoEncontradoError
from app.formas_pagamento.models import FormaPagamento
from app.formas_pagamento.repository import FormaPagamentoRepositorio


class FormaPagamentoService:

    def __init__(self, db: Session, repositorio: FormaPagamentoRepositorio):
        self.db = db
        self.repositorio = repositorio

    def criar(self, entidade: FormaPagamento) -> FormaPagamento:
        self.repositorio.adicionar(entidade)
        self.db.commit()
        return entidade

    def buscar(self, id_: int) -> FormaPagamento:
        entidade = self.repositorio.buscar_por_id(id_)
        if entidade is None:
            raise NaoEncontradoError(f"Forma de pagamento id={id_} nao encontrada.")
        return entidade

    def listar(self) -> list[FormaPagamento]:
        return self.repositorio.listar_todos()

    def excluir(self, id_: int) -> None:
        self.repositorio.excluir(id_)
        self.db.commit()
