"""PADRAO DE ARQUITETURA: Unit of Work (Fowler), com cara de context manager.

Uma venda mexe em quatro tabelas (venda, item_venda, produto, financeiro).
Ou tudo isso entra junto, ou nada entra: se o estoque baixar e a conta a
receber falhar, o sistema fica mentindo.

A Unidade de Trabalho e' a dona da transacao. Quem usa escreve:

    with self.uow:
        ...varias operacoes...
    # saiu sem excecao -> commit; estourou -> rollback

Nenhum Service chama `commit()` na mao: quem decide o fim da transacao e'
um lugar so'. `with` aninhado e' permitido: so' o mais externo comita.
"""
from __future__ import annotations

from sqlalchemy.orm import Session


class UnidadeDeTrabalho:
    def __init__(self, sessao: Session) -> None:
        self.sessao = sessao
        self._profundidade = 0  # permite `with` aninhado sem commitar cedo demais

    def __enter__(self) -> "UnidadeDeTrabalho":
        self._profundidade += 1
        return self

    def __exit__(self, tipo_erro, erro, traceback) -> bool:
        self._profundidade -= 1
        if self._profundidade > 0:
            return False
        if erro is not None:
            self.desfazer()
        else:
            self.confirmar()
        return False  # False = nao engole a excecao; o handler do main.py a traduz

    def confirmar(self) -> None:
        self.sessao.commit()

    def desfazer(self) -> None:
        self.sessao.rollback()

    def liberar(self) -> None:
        self.sessao.close()
