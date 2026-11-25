"""PADRAO ESTRUTURAL: Composite (GoF) - relatorios que contem relatorios.

Um relatorio simples (vendas, compras, contas a receber...) e' uma FOLHA.
Um relatorio consolidado e' um COMPOSTO que guarda outros relatorios -
folhas ou outros compostos - e responde as mesmas perguntas:

    ComponenteDeRelatorio
        total()      -> soma
        linhas()     -> as linhas do relatorio
        para_dict()  -> a arvore completa
    FolhaDeRelatorio     (Leaf)       RelatorioDeVendas, RelatorioDeCompras, ...
    RelatorioComposto    (Composite)  soma os totais dos filhos, recursivamente

    Resultado consolidado                       <- composto
    |-- Movimento do periodo                    <- composto
    |   |-- Vendas        (+)                   <- folha
    |   `-- Compras       (-)                   <- folha
    `-- Pendencias financeiras                  <- composto
        |-- A receber     (+)                   <- folha
        `-- A pagar       (-)                   <- folha

Quem consome (o service, o exportador) trata folha e composto do mesmo jeito:
nao ha `if isinstance(...)` em lugar nenhum.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from typing import Any, Dict, List, Optional

from app.criacionais.factory_method.fabrica_de_repositorios import FabricaDeRepositorios
from app.dominios.financeiro.models import PAGAR, PENDENTE, RECEBER

Linha = Dict[str, Any]
COLUNAS = ("secao", "id", "data", "descricao", "valor")


@dataclass(frozen=True)
class FiltroDePeriodo:
    data_inicio: Optional[date] = None
    data_fim: Optional[date] = None


class ComponenteDeRelatorio(ABC):
    titulo: str

    @abstractmethod
    def total(self) -> float: ...

    @abstractmethod
    def linhas(self) -> List[Linha]: ...

    @abstractmethod
    def para_dict(self) -> Dict[str, Any]: ...


# ---------------------------------------------------------------------------
# Leaf
# ---------------------------------------------------------------------------
class FolhaDeRelatorio(ComponenteDeRelatorio):
    sinal: int = 1  # +1 entra no resultado como receita, -1 como despesa

    def __init__(self, titulo: str, fabrica: FabricaDeRepositorios, filtro: FiltroDePeriodo) -> None:
        self.titulo = titulo
        self._fabrica = fabrica
        self._filtro = filtro
        self._cache: Optional[List[Linha]] = None

    @abstractmethod
    def _carregar(self) -> List[Linha]:
        """Cada folha sabe buscar as proprias linhas (sem a chave `secao`)."""

    def linhas(self) -> List[Linha]:
        if self._cache is None:
            self._cache = [{"secao": self.titulo, **linha} for linha in self._carregar()]
        return self._cache

    def total(self) -> float:
        return round(self.sinal * sum(linha["valor"] for linha in self.linhas()), 2)

    def para_dict(self) -> Dict[str, Any]:
        return {"titulo": self.titulo, "total": self.total(), "linhas": self.linhas(), "secoes": []}


class RelatorioDeVendas(FolhaDeRelatorio):
    sinal = 1

    def _carregar(self):
        vendas = self._fabrica.vendas().listar(self._filtro.data_inicio, self._filtro.data_fim)
        return [{"id": v.id, "data": v.data_venda, "descricao": f"Venda para o cliente {v.cliente_id}",
                 "valor": v.valor_total} for v in vendas]


class RelatorioDeCompras(FolhaDeRelatorio):
    sinal = -1

    def _carregar(self):
        compras = self._fabrica.compras().listar(self._filtro.data_inicio, self._filtro.data_fim)
        return [{"id": c.id, "data": c.data_compra, "descricao": f"Compra do fornecedor {c.fornecedor_id}",
                 "valor": c.valor_total} for c in compras]


class _ParcelasPendentes(FolhaDeRelatorio):
    tipo: int

    def _carregar(self):
        contas = self._fabrica.financeiros().listar(
            self._filtro.data_inicio, self._filtro.data_fim, self.tipo)
        return [{"id": p.id, "data": p.data_vencimento,
                 "descricao": f"Parcela {p.n_parcela} da conta {conta.id}", "valor": p.valor_final}
                for conta in contas for p in conta.parcelas if p.status == PENDENTE]


class RelatorioDeContasAReceber(_ParcelasPendentes):
    sinal = 1
    tipo = RECEBER


class RelatorioDeContasAPagar(_ParcelasPendentes):
    sinal = -1
    tipo = PAGAR


# ---------------------------------------------------------------------------
# Composite
# ---------------------------------------------------------------------------
class RelatorioComposto(ComponenteDeRelatorio):
    def __init__(self, titulo: str, *filhos: ComponenteDeRelatorio) -> None:
        self.titulo = titulo
        self._filhos: List[ComponenteDeRelatorio] = list(filhos)

    def adicionar(self, filho: ComponenteDeRelatorio) -> "RelatorioComposto":
        self._filhos.append(filho)
        return self

    def remover(self, filho: ComponenteDeRelatorio) -> None:
        self._filhos.remove(filho)

    @property
    def filhos(self) -> List[ComponenteDeRelatorio]:
        return list(self._filhos)

    def total(self) -> float:
        return round(sum(filho.total() for filho in self._filhos), 2)

    def linhas(self) -> List[Linha]:
        return [linha for filho in self._filhos for linha in filho.linhas()]

    def para_dict(self) -> Dict[str, Any]:
        return {"titulo": self.titulo, "total": self.total(), "linhas": [],
                "secoes": [filho.para_dict() for filho in self._filhos]}


def montar_relatorio_consolidado(fabrica: FabricaDeRepositorios,
                                 filtro: FiltroDePeriodo) -> RelatorioComposto:
    return RelatorioComposto(
        "Resultado consolidado",
        RelatorioComposto("Movimento do periodo",
                          RelatorioDeVendas("Vendas", fabrica, filtro),
                          RelatorioDeCompras("Compras", fabrica, filtro)),
        RelatorioComposto("Pendencias financeiras",
                          RelatorioDeContasAReceber("A receber", fabrica, filtro),
                          RelatorioDeContasAPagar("A pagar", fabrica, filtro)),
    )
