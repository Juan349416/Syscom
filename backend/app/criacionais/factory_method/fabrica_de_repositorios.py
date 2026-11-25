"""PADRAO CRIACIONAL: Factory Method (GoF) - quem sabe criar um repositorio.

Antes, cada controller tinha uma funcao `get_*_repositorio` quase igual (onze
copias!) e cada Service recebia cinco repositorios soltos no construtor. Um
repositorio novo mexia em tres arquivos.

Aqui o CRIADOR (`FabricaDeRepositorios`) declara o metodo-fabrica abstrato
`criar(tipo)`; as subclasses decidem COMO o produto e' construido:

    FabricaDeRepositorios          <- Creator (abstrata)
        criar(tipo)  <- FACTORY METHOD
        produtos(), vendas()...    <- atalhos com nome de negocio
    FabricaSQLAlchemy              <- ConcreteCreator: repositorios sobre uma Session

O Service pede `self.fabrica.produtos()` e nao sabe de onde veio a sessao.
Como a fabrica e' abstrata, um teste pode injetar uma fabrica falsa e rodar
as regras de negocio sem banco nenhum (veja testes/test_padroes.py).
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, Type, TypeVar

from sqlalchemy.orm import Session

from app.arquitetura.repository.base import Repositorio
from app.dominios.auth.repository import UsuarioRepositorio
from app.dominios.categorias.repository import CategoriaRepositorio
from app.dominios.clientes.repository import ClienteRepositorio
from app.dominios.compras.repository import CompraRepositorio
from app.dominios.financeiro.repository import FinanceiroParcelaRepositorio, FinanceiroRepositorio
from app.dominios.formas_pagamento.repository import FormaPagamentoRepositorio
from app.dominios.fornecedores.repository import FornecedorRepositorio
from app.dominios.produtos.repository import ProdutoRepositorio
from app.dominios.tipos_conta.repository import TipoContaRepositorio
from app.dominios.vendas.repository import VendaRepositorio

R = TypeVar("R", bound=Repositorio)


class FabricaDeRepositorios(ABC):
    """Creator: define QUAIS repositorios existem, nao COMO sao construidos."""

    @abstractmethod
    def criar(self, tipo: Type[R]) -> R:
        """O FACTORY METHOD: o unico ponto que sabe instanciar um repositorio."""

    # Atalhos com nome de negocio - deixam o codigo do Service legivel.
    def categorias(self) -> CategoriaRepositorio:
        return self.criar(CategoriaRepositorio)

    def fornecedores(self) -> FornecedorRepositorio:
        return self.criar(FornecedorRepositorio)

    def clientes(self) -> ClienteRepositorio:
        return self.criar(ClienteRepositorio)

    def produtos(self) -> ProdutoRepositorio:
        return self.criar(ProdutoRepositorio)

    def formas_pagamento(self) -> FormaPagamentoRepositorio:
        return self.criar(FormaPagamentoRepositorio)

    def tipos_conta(self) -> TipoContaRepositorio:
        return self.criar(TipoContaRepositorio)

    def compras(self) -> CompraRepositorio:
        return self.criar(CompraRepositorio)

    def vendas(self) -> VendaRepositorio:
        return self.criar(VendaRepositorio)

    def financeiros(self) -> FinanceiroRepositorio:
        return self.criar(FinanceiroRepositorio)

    def parcelas(self) -> FinanceiroParcelaRepositorio:
        return self.criar(FinanceiroParcelaRepositorio)

    def usuarios(self) -> UsuarioRepositorio:
        return self.criar(UsuarioRepositorio)


class FabricaSQLAlchemy(FabricaDeRepositorios):
    """ConcreteCreator: a fabrica que a aplicacao usa de verdade.

    Guarda os repositorios ja criados: dentro de uma mesma requisicao, pedir
    `produtos()` duas vezes devolve o MESMO objeto, sobre a MESMA sessao - ou
    seja, a mesma transacao (veja Unit of Work).

    Se `registrar_chamadas=True`, cada repositorio sai embrulhado no
    Decorator `RepositorioComLog` (RNF-S002) - o Service nem percebe.
    """

    def __init__(self, sessao: Session, registrar_chamadas: bool = False) -> None:
        self.sessao = sessao
        self.registrar_chamadas = registrar_chamadas
        self._cache: Dict[type, Repositorio] = {}

    def criar(self, tipo: Type[R]) -> R:
        if tipo not in self._cache:
            repositorio = tipo(self.sessao)
            if self.registrar_chamadas:
                from app.estruturais.decorator.repositorio_com_log import RepositorioComLog
                repositorio = RepositorioComLog(repositorio)
            self._cache[tipo] = repositorio
        return self._cache[tipo]  # type: ignore[return-value]
