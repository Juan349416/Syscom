"""Service Layer dos cadastros simples (RF001-RF005), com Template Method.

`criar`, `buscar`, `listar` e `excluir` sao iguais para Categoria, Cliente,
Fornecedor, FormaPagamento, TipoConta e Produto. O roteiro e' escrito UMA
vez aqui; cada dominio declara so' o que muda (qual repositorio usa, o rotulo
da mensagem de erro e, se precisar, o gancho `validar_antes_de_criar`).
"""
from __future__ import annotations

from typing import Generic, List, Type, TypeVar

from app.arquitetura.repository.base import Repositorio
from app.arquitetura.service_layer.service_base import ServiceBase
from app.nucleo.erros import NaoEncontradoError

T = TypeVar("T")


class CadastroService(ServiceBase, Generic[T]):
    # --- o que cada dominio preenche -------------------------------------
    tipo_repositorio: Type[Repositorio]
    rotulo: str = "Registro"

    @property
    def repositorio(self) -> Repositorio[T]:
        # FACTORY METHOD: o service nao instancia o repositorio, pede a fabrica.
        return self.fabrica.criar(self.tipo_repositorio)

    # --- o template: o roteiro fixo -------------------------------------
    def criar(self, entidade: T) -> T:
        self.validar_antes_de_criar(entidade)      # gancho 1
        with self.uow:                             # UNIT OF WORK
            self.repositorio.adicionar(entidade)
        return entidade

    def buscar(self, id_: int) -> T:
        entidade = self.repositorio.buscar_por_id(id_)
        if entidade is None:
            raise NaoEncontradoError(f"{self.rotulo} id={id_} nao encontrado(a).")
        return entidade

    def listar(self) -> List[T]:
        return self.repositorio.listar_todos()

    def excluir(self, id_: int) -> None:
        with self.uow:
            self.repositorio.excluir(id_)

    # --- o gancho: vazio aqui, preenchido por quem precisar -------------
    def validar_antes_de_criar(self, entidade: T) -> None:
        return None
