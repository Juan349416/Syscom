"""PADRAO: Domain Model (Fowler).

Classes Python puras: nao importam FastAPI, nao importam SQLAlchemy, nao
sabem o que e' uma requisicao HTTP. As regras que dizem respeito SO' a um
objeto moram dentro dele (`Produto.pode_vender`, `Parcela.dar_baixa`); as
regras que coordenam varios objetos ficam nos Services.

Comparando com o SisCom em Java: e' o equivalente as suas entidades do
pacote `venda.p2.model`, mas sem as anotacoes do Hibernate -- o mapeamento
fica separado, em app/database.py (Data Mapper).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional

# Constantes de dominio (RNF-P010)
PAGAR = 0     # conta gerada por uma compra
RECEBER = 1   # conta gerada por uma venda
PENDENTE = 0
PAGA = 1

A_VISTA = 0
A_PRAZO = 1


@dataclass
class Categoria:
    nome: str
    id: Optional[int] = None


@dataclass
class Fornecedor:
    nome_fantasia: str
    razao_social: str = ""
    cnpj: str = ""
    id: Optional[int] = None


@dataclass
class Cliente:
    nome: str
    cpf: str
    rg: str = ""
    endereco: str = ""
    telefone: str = ""
    id: Optional[int] = None


@dataclass
class Produto:
    nome: str
    categoria_id: int
    preco_medio: float = 0.0
    qtde_estoque: int = 0
    valor_ultima_compra: float = 0.0
    valor_ultima_venda: float = 0.0
    id: Optional[int] = None

    def pode_vender(self, quantidade: int) -> bool:
        """RNF-P003: nao vende se o estoque ficaria abaixo de zero."""
        return self.qtde_estoque >= quantidade and self.qtde_estoque >= 1

    def registrar_venda(self, quantidade: int, valor_unitario: float) -> None:
        """RNF-P001 / RNF-P005."""
        self.qtde_estoque -= quantidade
        self.valor_ultima_venda = valor_unitario

    def registrar_compra(self, quantidade: int, valor_unitario: float) -> None:
        """RNF-P002 / RNF-P006 / RNF-P007."""
        self.qtde_estoque += quantidade
        self.valor_ultima_compra = valor_unitario
        self.preco_medio = round(
            (self.preco_medio + valor_unitario) / 2 if self.preco_medio else valor_unitario, 2
        )


@dataclass
class FormaPagamento:
    nome: str
    qtde_parcela: int
    prazo: int             # dias entre uma parcela e a proxima
    avista_aprazo: int     # 0 = a vista, 1 = a prazo
    id: Optional[int] = None

    def e_a_vista(self) -> bool:
        return self.avista_aprazo == A_VISTA


@dataclass
class TipoConta:
    descricao: str
    id: Optional[int] = None


@dataclass
class ItemCompra:
    produto_id: int
    quantidade: int
    valor_unitario: float
    id: Optional[int] = None

    @property
    def subtotal(self) -> float:
        return round(self.quantidade * self.valor_unitario, 2)


@dataclass
class Compra:
    fornecedor_id: int
    data_compra: date
    itens: List[ItemCompra] = field(default_factory=list)
    id: Optional[int] = None

    @property
    def valor_total(self) -> float:
        return round(sum(item.subtotal for item in self.itens), 2)


@dataclass
class ItemVenda:
    produto_id: int
    quantidade: int
    valor_unitario: float
    id: Optional[int] = None

    @property
    def subtotal(self) -> float:
        return round(self.quantidade * self.valor_unitario, 2)


@dataclass
class Venda:
    cliente_id: int
    data_venda: date
    itens: List[ItemVenda] = field(default_factory=list)
    id: Optional[int] = None

    @property
    def valor_total(self) -> float:
        return round(sum(item.subtotal for item in self.itens), 2)


@dataclass
class FinanceiroParcela:
    n_parcela: int
    data_vencimento: date
    valor_original: float
    valor_final: float
    status: int = PENDENTE
    desconto: float = 0.0
    acrescimo: float = 0.0
    data_pagamento: Optional[date] = None
    id: Optional[int] = None
    financeiro_id: Optional[int] = None

    def esta_paga(self) -> bool:
        return self.status == PAGA

    def dar_baixa(self, data_pagamento: date) -> None:
        """RF011: a propria parcela sabe o que e' "receber baixa"."""
        self.status = PAGA
        self.data_pagamento = data_pagamento
        self.valor_final = round(self.valor_original - self.desconto + self.acrescimo, 2)


@dataclass
class Financeiro:
    data_conta: date
    pagar_ou_receber: int
    forma_pagamento_id: int
    compra_id: Optional[int] = None
    venda_id: Optional[int] = None
    tipo_conta_id: Optional[int] = None
    parcelas: List[FinanceiroParcela] = field(default_factory=list)
    id: Optional[int] = None

    # Nao ha' mais um `Financeiro.gerar(...)` gigante aqui: montar um
    # Financeiro com suas parcelas virou trabalho do FinanceiroBuilder
    # (padrao Builder, em builders.py), que por sua vez delega o calculo
    # das parcelas a uma Strategy.

    @property
    def valor_total(self) -> float:
        return round(sum(parcela.valor_original for parcela in self.parcelas), 2)


@dataclass
class Usuario:
    nome: str
    login: str
    senha_hash: str
    perfil: str = "FUNCIONARIO"
    id: Optional[int] = None

    def e_admin(self) -> bool:
        return self.perfil == "ADMIN"
