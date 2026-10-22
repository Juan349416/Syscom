# -*- coding: utf-8 -*-
"""app/formas_pagamento/repository.py — as consultas do dominio FormaPagamento."""

from __future__ import annotations

from app.nucleo.repository_base import RepositorioBase
from app.formas_pagamento.models import FormaPagamento


class FormaPagamentoRepositorio(RepositorioBase):
    classe_entidade = FormaPagamento
