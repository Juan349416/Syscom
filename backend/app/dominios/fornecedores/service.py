# -*- coding: utf-8 -*-
"""app/dominios/fornecedores/service.py - o cadastro de Fornecedor (RF001-RF004).

Service Layer sobre o Template Method de `CadastroService`: o roteiro
(criar, buscar, listar, excluir) e a transacao (Unit of Work) ja vem pronto;
aqui so' se declara qual repositorio usar."""

from __future__ import annotations

from app.arquitetura.service_layer.cadastro_service import CadastroService
from app.dominios.fornecedores.models import Fornecedor
from app.dominios.fornecedores.repository import FornecedorRepositorio


class FornecedorService(CadastroService[Fornecedor]):
    tipo_repositorio = FornecedorRepositorio
    rotulo = "Fornecedor"
