"""Service Layer dos cadastros simples (RF001-RF005), com Template Method.

`criar`, `buscar`, `listar`, `atualizar` e `excluir` sao iguais para Categoria, Cliente,
Fornecedor, FormaPagamento, TipoConta e Produto. O roteiro e' escrito UMA
vez aqui; cada dominio declara so' o que muda (qual repositorio usa, o rotulo
da mensagem de erro e, se precisar, o gancho `validar_antes_de_criar`).
"""
from __future__ import annotations

from typing import Any, Dict, Generic, List, Type, TypeVar

from sqlalchemy.exc import IntegrityError

from app.arquitetura.repository.base import Repositorio
from app.arquitetura.service_layer.service_base import ServiceBase
from app.nucleo.erros import NaoEncontradoError, RegraDeNegocioError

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

    def atualizar(self, id_: int, dados: Dict[str, Any]) -> T:
        """Edita um cadastro existente (o "U" do CRUD)."""
        entidade = self.buscar(id_)                          # 404 se nao existir
        self.validar_antes_de_atualizar(entidade, dados)     # gancho 2
        with self.uow:                                       # UNIT OF WORK
            for campo, valor in dados.items():
                setattr(entidade, campo, valor)
        return entidade

    def excluir(self, id_: int) -> None:
        self.buscar(id_)                                     # 404 se nao existir
        try:
            with self.uow:
                self.repositorio.excluir(id_)
        except IntegrityError:
            # o banco recusou porque ha registros apontando para este (FK):
            # vira uma recusa de negocio (409) em vez de um erro 500.
            self.uow.desfazer()
            raise RegraDeNegocioError(
                f"{self.rotulo} id={id_} nao pode ser excluido(a): "
                "esta em uso por outros registros."
            )

    # --- o gancho: vazio aqui, preenchido por quem precisar -------------
    def validar_antes_de_criar(self, entidade: T) -> None:
        return None

    def validar_antes_de_atualizar(self, entidade: T, dados: Dict[str, Any]) -> None:
        return None
