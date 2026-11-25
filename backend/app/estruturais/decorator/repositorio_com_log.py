"""PADRAO ESTRUTURAL: Decorator (GoF) - repositorio que registra cada chamada.

RNF-S002 pede log de cada metodo executado. Em vez de espalhar
`log.info(...)` dentro de onze repositorios (e de misturar log com consulta),
um objeto EMBRULHA qualquer repositorio, tem a MESMA interface e registra a
chamada antes de delegar:

    service -> RepositorioComLog -> ProdutoRepositorio -> Session

Como o decorador e' tambem um `Repositorio`, o Service nao percebe a
diferenca; e como ele delega os metodos desconhecidos via `__getattr__`,
as consultas especificas de cada dominio (`contar_vendas_do_mes_por_cpf`,
`listar`...) tambem sao registradas, sem escrever uma linha por metodo.
O log registra a CHAMADA e o tempo - nao promete que a transacao deu commit.
"""
from __future__ import annotations

import logging
import time
from typing import Any, Callable, List, Optional, TypeVar

from app.arquitetura.repository.base import Repositorio

T = TypeVar("T")
log = logging.getLogger("siscom.repositorio")


class RepositorioComLog(Repositorio[T]):
    def __init__(self, interno: Repositorio[T]) -> None:
        self._interno = interno

    # --- a interface Repositorio: cada metodo registra e delega ---------
    def adicionar(self, entidade: T) -> T:
        return self._registrar("adicionar", self._interno.adicionar, entidade)

    def buscar_por_id(self, id_: int) -> Optional[T]:
        return self._registrar("buscar_por_id", self._interno.buscar_por_id, id_)

    def listar_todos(self) -> List[T]:
        return self._registrar("listar_todos", self._interno.listar_todos)

    def excluir(self, id_: int) -> None:
        return self._registrar("excluir", self._interno.excluir, id_)

    # --- tudo o que e' especifico do repositorio embrulhado -------------
    def __getattr__(self, nome: str) -> Any:
        atributo = getattr(self._interno, nome)
        if callable(atributo):
            return lambda *args, **kwargs: self._registrar(nome, atributo, *args, **kwargs)
        return atributo

    def _registrar(self, nome: str, funcao: Callable[..., Any], *args, **kwargs) -> Any:
        rotulo = f"{type(self._interno).__name__}.{nome}"
        inicio = time.perf_counter()
        try:
            resultado = funcao(*args, **kwargs)
        except Exception:
            log.exception("%s falhou", rotulo)
            raise
        log.info("%s (%.1fms)", rotulo, (time.perf_counter() - inicio) * 1000)
        return resultado
