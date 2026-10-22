# -*- coding: utf-8 -*-
"""
app/tipos_conta/repository.py

As consultas do dominio TipoConta. O CRUD generico vem de
app/nucleo/repository_base.py - aqui so declaramos qual entidade este
repositorio trata.
"""

from __future__ import annotations

from app.nucleo.repository_base import RepositorioBase
from app.tipos_conta.models import TipoConta


class TipoContaRepositorio(RepositorioBase):
    classe_entidade = TipoConta
