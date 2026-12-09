# -*- coding: utf-8 -*-
"""app/dominios/produtos/service.py - o cadastro de Produto (RF001-RF005).

Service Layer sobre o Template Method de `CadastroService`: so' o gancho
de validacao e' reescrito; criar/buscar/listar/excluir vem de graca."""

from __future__ import annotations

from typing import Any, Dict

from app.arquitetura.service_layer.cadastro_service import CadastroService
from app.dominios.produtos.models import Produto
from app.dominios.produtos.repository import ProdutoRepositorio
from app.nucleo.erros import NaoEncontradoError


class ProdutoService(CadastroService[Produto]):
    tipo_repositorio = ProdutoRepositorio
    rotulo = "Produto"

    def validar_antes_de_criar(self, entidade: Produto) -> None:
        # RF005: produto so' existe com categoria valida. Checar aqui (e nao
        # confiar na FK do banco) devolve 404 limpo em qualquer SGBD - o
        # PostgreSQL imporia a FK com um erro 500; o SQLite nem a impoe.
        if self.fabrica.categorias().buscar_por_id(entidade.categoria_id) is None:
            raise NaoEncontradoError(f"Categoria id={entidade.categoria_id} nao encontrada.")

    def validar_antes_de_atualizar(self, entidade: Produto, dados: Dict[str, Any]) -> None:
        # RF005 tambem vale na edicao: nao da' para mover o produto para uma
        # categoria que nao existe.
        categoria_id = dados.get("categoria_id")
        if categoria_id is not None and self.fabrica.categorias().buscar_por_id(categoria_id) is None:
            raise NaoEncontradoError(f"Categoria id={categoria_id} nao encontrada.")
