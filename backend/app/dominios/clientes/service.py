# -*- coding: utf-8 -*-
"""app/dominios/clientes/service.py - o cadastro de Cliente (RF001-RF004).

Service Layer sobre o Template Method de `CadastroService`: o roteiro
(criar, buscar, listar, excluir) e a transacao (Unit of Work) ja vem pronto;
aqui so' se declara qual repositorio usar."""

from __future__ import annotations

from app.arquitetura.service_layer.cadastro_service import CadastroService
from app.dominios.clientes.models import Cliente
from app.dominios.clientes.repository import ClienteRepositorio


class ClienteService(CadastroService[Cliente]):
    tipo_repositorio = ClienteRepositorio
    rotulo = "Cliente"
