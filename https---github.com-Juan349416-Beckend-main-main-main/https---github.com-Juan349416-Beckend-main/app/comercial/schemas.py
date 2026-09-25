"""PADRAO: DTO (Data Transfer Object, Fowler).

Os schemas Pydantic sao o CONTRATO da API -- de proposito diferentes das
entidades de dominio. Duas razoes:
- seguranca: `UsuarioSaida` nao tem `senha_hash`, entao e' impossivel
  vazar o hash por descuido;
- independencia: mudar um campo interno do dominio nao quebra quem
  consome a API, e vice-versa.

Tambem e' aqui que a validacao de entrada acontece (`Field(gt=0)`): dados
invalidos nem chegam ao Service.
"""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------------------------
# Cadastros simples
# ---------------------------------------------------------------------------
class CategoriaEntrada(BaseModel):
    nome: str


class CategoriaSaida(CategoriaEntrada):
    model_config = ConfigDict(from_attributes=True)
    id: int


class FornecedorEntrada(BaseModel):
    nome_fantasia: str
    razao_social: str = ""
    cnpj: str = ""


class FornecedorSaida(FornecedorEntrada):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ClienteEntrada(BaseModel):
    nome: str
    cpf: str
    rg: str = ""
    endereco: str = ""
    telefone: str = ""


class ClienteSaida(ClienteEntrada):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ProdutoEntrada(BaseModel):
    nome: str
    categoria_id: int
    qtde_estoque: int = 0


class ProdutoSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    categoria_id: int
    preco_medio: float
    qtde_estoque: int
    valor_ultima_compra: float
    valor_ultima_venda: float


class FormaPagamentoEntrada(BaseModel):
    nome: str
    qtde_parcela: int = Field(ge=1)
    prazo: int = Field(ge=0, description="dias entre uma parcela e a proxima")
    avista_aprazo: int = Field(ge=0, le=1, description="0=a vista, 1=a prazo")


class FormaPagamentoSaida(FormaPagamentoEntrada):
    model_config = ConfigDict(from_attributes=True)
    id: int


class TipoContaEntrada(BaseModel):
    descricao: str


class TipoContaSaida(TipoContaEntrada):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---------------------------------------------------------------------------
# Compra / Venda
# ---------------------------------------------------------------------------
class ItemEntrada(BaseModel):
    produto_id: int
    quantidade: int = Field(gt=0)
    valor_unitario: float = Field(gt=0)


class ItemSaida(ItemEntrada):
    model_config = ConfigDict(from_attributes=True)
    id: int


class CompraEntrada(BaseModel):
    fornecedor_id: int
    forma_pagamento_id: int
    data_compra: Optional[date] = None
    itens: List[ItemEntrada]


class CompraSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    fornecedor_id: int
    data_compra: date
    itens: List[ItemSaida]
    valor_total: float


class VendaEntrada(BaseModel):
    cliente_id: int
    forma_pagamento_id: int
    data_venda: Optional[date] = None
    itens: List[ItemEntrada]


class VendaSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    cliente_id: int
    data_venda: date
    itens: List[ItemSaida]
    valor_total: float


# ---------------------------------------------------------------------------
# Financeiro
# ---------------------------------------------------------------------------
class ParcelaSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    n_parcela: int
    data_vencimento: date
    data_pagamento: Optional[date]
    valor_original: float
    valor_final: float
    status: int


class FinanceiroSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    data_conta: date
    pagar_ou_receber: int
    compra_id: Optional[int]
    venda_id: Optional[int]
    parcelas: List[ParcelaSaida]


class BaixaEntrada(BaseModel):
    data_pagamento: Optional[date] = None


# ---------------------------------------------------------------------------
# Autenticacao
# ---------------------------------------------------------------------------
class TokenSaida(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UsuarioSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    login: str
    perfil: str


class UsuarioEntrada(BaseModel):
    nome: str = Field(min_length=2)
    login: str = Field(min_length=3)
    senha: str = Field(min_length=6)
    perfil: str = Field(default="FUNCIONARIO", pattern="^(ADMIN|FUNCIONARIO)$")
