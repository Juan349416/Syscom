"""PADROES: Repository (Fowler) + Template Method (GoF).

- Repository: cada classe finge ser uma colecao em memoria
  (`adicionar`, `buscar_por_id`, `listar_todos`, `excluir`). O resto do
  sistema nunca escreve SQL -- atende o RF016.
- Template Method: `RepositorioBase` ja escreveu o ALGORITMO das quatro
  operacoes; as subclasses so' preenchem o "buraco" `classe_entidade` e,
  quando precisam, acrescentam consultas proprias. E' o mesmo papel do seu
  `GenericDAO<T>` no projeto Java.
"""
from __future__ import annotations

from typing import Generic, List, Optional, Type, TypeVar

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.comercial import models
from app.nucleo.repository_base import intervalo_do_mes

T = TypeVar("T")


class RepositorioBase(Generic[T]):
    """O "template": o passo a passo esta' aqui, o tipo concreto vem da filha."""

    classe_entidade: Type[T]

    def __init__(self, sessao: Session) -> None:
        self.sessao = sessao

    def adicionar(self, entidade: T) -> T:
        self.sessao.add(entidade)
        self.sessao.flush()  # gera o id sem encerrar a transacao (quem commita e' a UoW)
        return entidade

    def buscar_por_id(self, id_: int) -> Optional[T]:
        return self.sessao.get(self.classe_entidade, id_)

    def listar_todos(self) -> List[T]:
        return list(self.sessao.scalars(select(self.classe_entidade)))

    def excluir(self, id_: int) -> None:
        entidade = self.buscar_por_id(id_)
        if entidade is not None:
            self.sessao.delete(entidade)

    def _aplicar_periodo(self, stmt, coluna, data_inicio, data_fim):
        """Gancho reaproveitado pelos relatorios (RF012-RF014)."""
        if data_inicio:
            stmt = stmt.where(coluna >= data_inicio)
        if data_fim:
            stmt = stmt.where(coluna <= data_fim)
        return stmt


class CategoriaRepositorio(RepositorioBase[models.Categoria]):
    classe_entidade = models.Categoria


class FornecedorRepositorio(RepositorioBase[models.Fornecedor]):
    classe_entidade = models.Fornecedor


class ClienteRepositorio(RepositorioBase[models.Cliente]):
    classe_entidade = models.Cliente

    def contar_vendas_do_mes_por_cpf(self, cpf: str, ano_mes: str) -> int:
        """RNF-P004: quantas vendas esse CPF ja fez no mes ("AAAA-MM")."""
        from app.database import venda_table  # import tardio: evita ciclo

        inicio, fim = intervalo_do_mes(ano_mes)
        resultado = self.sessao.execute(
            select(func.count(venda_table.c.id))
            .select_from(venda_table)
            .join(models.Cliente, models.Cliente.id == venda_table.c.cliente_id)
            .where(
                models.Cliente.cpf == cpf,
                venda_table.c.data_venda >= inicio,
                venda_table.c.data_venda < fim,
            )
        )
        return resultado.scalar_one()


class ProdutoRepositorio(RepositorioBase[models.Produto]):
    classe_entidade = models.Produto


class FormaPagamentoRepositorio(RepositorioBase[models.FormaPagamento]):
    classe_entidade = models.FormaPagamento


class TipoContaRepositorio(RepositorioBase[models.TipoConta]):
    classe_entidade = models.TipoConta


class CompraRepositorio(RepositorioBase[models.Compra]):
    classe_entidade = models.Compra

    def listar(self, data_inicio=None, data_fim=None, fornecedor_id: int = None) -> List[models.Compra]:
        """RF013."""
        stmt = self._aplicar_periodo(
            select(models.Compra), models.Compra.data_compra, data_inicio, data_fim
        )
        if fornecedor_id:
            stmt = stmt.where(models.Compra.fornecedor_id == fornecedor_id)
        compras = list(self.sessao.scalars(stmt))
        for compra in compras:
            _ = compra.itens  # carrega antes de devolver
        return compras


class VendaRepositorio(RepositorioBase[models.Venda]):
    classe_entidade = models.Venda

    def listar(self, data_inicio=None, data_fim=None, cliente_id: int = None) -> List[models.Venda]:
        """RF012."""
        stmt = self._aplicar_periodo(
            select(models.Venda), models.Venda.data_venda, data_inicio, data_fim
        )
        if cliente_id:
            stmt = stmt.where(models.Venda.cliente_id == cliente_id)
        vendas = list(self.sessao.scalars(stmt))
        for venda in vendas:
            _ = venda.itens
        return vendas


class FinanceiroRepositorio(RepositorioBase[models.Financeiro]):
    classe_entidade = models.Financeiro

    def listar(self, data_inicio=None, data_fim=None, pagar_ou_receber: int = None) -> List[models.Financeiro]:
        """RF014."""
        stmt = self._aplicar_periodo(
            select(models.Financeiro), models.Financeiro.data_conta, data_inicio, data_fim
        )
        if pagar_ou_receber is not None:
            stmt = stmt.where(models.Financeiro.pagar_ou_receber == pagar_ou_receber)
        financeiros = list(self.sessao.scalars(stmt))
        for financeiro in financeiros:
            _ = financeiro.parcelas
        return financeiros


class FinanceiroParcelaRepositorio(RepositorioBase[models.FinanceiroParcela]):
    classe_entidade = models.FinanceiroParcela


class UsuarioRepositorio(RepositorioBase[models.Usuario]):
    classe_entidade = models.Usuario

    def buscar_por_login(self, login: str) -> Optional[models.Usuario]:
        return self.sessao.scalars(
            select(models.Usuario).where(models.Usuario.login == login)
        ).first()

    def existe_algum(self) -> bool:
        return self.sessao.scalars(select(models.Usuario)).first() is not None
