# -*- coding: utf-8 -*-
"""app/dominios/categorias/service.py - o cadastro de Categoria (RF001-RF004).

Service Layer sobre o Template Method de `CadastroService`: o roteiro
(criar, buscar, listar, excluir) e a transacao (Unit of Work) ja vem pronto;
aqui so' se declara qual repositorio usar."""

from __future__ import annotations

from app.arquitetura.service_layer.cadastro_service import CadastroService
from app.dominios.categorias.models import Categoria
from app.dominios.categorias.repository import CategoriaRepositorio


class CategoriaService(CadastroService[Categoria]):
    tipo_repositorio = CategoriaRepositorio
    rotulo = "Categoria"
