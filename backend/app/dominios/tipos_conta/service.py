# -*- coding: utf-8 -*-
"""app/dominios/tipos_conta/service.py - o cadastro de TipoConta (RF001-RF004).

Service Layer sobre o Template Method de `CadastroService`: o roteiro
(criar, buscar, listar, excluir) e a transacao (Unit of Work) ja vem pronto;
aqui so' se declara qual repositorio usar."""

from __future__ import annotations

from app.arquitetura.service_layer.cadastro_service import CadastroService
from app.dominios.tipos_conta.models import TipoConta
from app.dominios.tipos_conta.repository import TipoContaRepositorio


class TipoContaService(CadastroService[TipoConta]):
    tipo_repositorio = TipoContaRepositorio
    rotulo = "Tipo de conta"
