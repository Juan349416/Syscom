"""PADROES: Abstract Factory + Factory Method (GoF).

Antes, o controller tinha ONZE funcoes quase identicas
(`get_categoria_repositorio`, `get_cliente_repositorio`, ...) e cada Service
recebia cinco repositorios soltos no construtor. Se um repositorio novo
aparecesse, varios arquivos mudavam.

Agora existe uma fabrica: os Services pedem `fabrica.produtos()` e nao sabem
como o objeto foi construido nem de onde veio a sessao. Como a fabrica e'
ABSTRATA, da' para plugar uma `FabricaEmMemoria` nos testes e rodar as
regras de negocio sem banco nenhum.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Type

from sqlalchemy.orm import Session

from app.comercial import repository as repo


class FabricaDeRepositorios(ABC):
    """Abstract Factory: define QUAIS repositorios existem, nao COMO sao feitos."""

    @abstractmethod
    def criar(self, tipo: Type[repo.RepositorioBase]) -> repo.RepositorioBase:
        """Factory Method: o unico ponto que sabe instanciar um repositorio."""

    # Atalhos com nome de negocio -- deixam o codigo do Service legivel.
    def categorias(self) -> repo.CategoriaRepositorio:
        return self.criar(repo.CategoriaRepositorio)

    def fornecedores(self) -> repo.FornecedorRepositorio:
        return self.criar(repo.FornecedorRepositorio)

    def clientes(self) -> repo.ClienteRepositorio:
        return self.criar(repo.ClienteRepositorio)

    def produtos(self) -> repo.ProdutoRepositorio:
        return self.criar(repo.ProdutoRepositorio)

    def formas_pagamento(self) -> repo.FormaPagamentoRepositorio:
        return self.criar(repo.FormaPagamentoRepositorio)

    def tipos_conta(self) -> repo.TipoContaRepositorio:
        return self.criar(repo.TipoContaRepositorio)

    def compras(self) -> repo.CompraRepositorio:
        return self.criar(repo.CompraRepositorio)

    def vendas(self) -> repo.VendaRepositorio:
        return self.criar(repo.VendaRepositorio)

    def financeiros(self) -> repo.FinanceiroRepositorio:
        return self.criar(repo.FinanceiroRepositorio)

    def parcelas(self) -> repo.FinanceiroParcelaRepositorio:
        return self.criar(repo.FinanceiroParcelaRepositorio)

    def usuarios(self) -> repo.UsuarioRepositorio:
        return self.criar(repo.UsuarioRepositorio)


class FabricaSQLAlchemy(FabricaDeRepositorios):
    """A fabrica concreta que a aplicacao usa de verdade.

    Guarda os repositorios ja criados (`self._cache`): dentro de uma mesma
    requisicao, pedir `produtos()` duas vezes devolve o MESMO objeto, sobre
    a MESMA sessao -- ou seja, a mesma transacao (ver Unit of Work).
    """

    def __init__(self, sessao: Session) -> None:
        self.sessao = sessao
        self._cache: dict = {}

    def criar(self, tipo: Type[repo.RepositorioBase]) -> repo.RepositorioBase:
        if tipo not in self._cache:
            self._cache[tipo] = tipo(self.sessao)
        return self._cache[tipo]
