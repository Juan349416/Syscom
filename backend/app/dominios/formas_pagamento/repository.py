# -*- coding: utf-8 -*-
"""app/formas_pagamento/repository.py — as consultas do dominio FormaPagamento."""

from __future__ import annotations

from app.arquitetura.repository.base import RepositorioSQLAlchemy
from app.dominios.formas_pagamento.models import FormaPagamento


class FormaPagamentoRepositorio(RepositorioSQLAlchemy):
    classe_entidade = FormaPagamento
