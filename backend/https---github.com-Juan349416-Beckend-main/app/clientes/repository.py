# -*- coding: utf-8 -*-
"""
app/clientes/repository.py

As consultas do dominio Cliente. O CRUD generico vem de
app/nucleo/repository_base.py - aqui so declaramos qual entidade este
repositorio trata.
"""

from __future__ import annotations

from app.nucleo.repository_base import RepositorioBase
from app.clientes.models import Cliente


class ClienteRepositorio(RepositorioBase):
    classe_entidade = Cliente
