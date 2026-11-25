# -*- coding: utf-8 -*-
"""
app/clientes/repository.py

As consultas do dominio Cliente. O CRUD generico vem de
app/arquitetura/repository/base.py - aqui so declaramos qual entidade este
repositorio trata.
"""

from __future__ import annotations

from app.arquitetura.repository.base import RepositorioSQLAlchemy
from app.dominios.clientes.models import Cliente


class ClienteRepositorio(RepositorioSQLAlchemy):
    classe_entidade = Cliente
