# -*- coding: utf-8 -*-
"""
app/database.py

A conexao e o esquema. Fica no nivel de app/ (e nao dentro de um
dominio) porque e infraestrutura compartilhada por todos: uma unica
engine, uma unica MetaData, um unico ponto que amarra (mapeia) cada
entidade de dominio - que moram em app/<dominio>/models.py - a sua
tabela (Data Mapper). As entidades continuam sem saber que um banco
existe; e este arquivo que sabe.

Nome do banco segue o padrao pedido no enunciado (RNF-T003):
"SisCom_comercial_prog2_seuNome" - troque "seuNome" pelo seu nome na
variavel DATABASE_URL do .env (ver .env.example).
"""

from sqlalchemy import (
    Table, Column, Integer, String, Float, Date, ForeignKey, MetaData, create_engine,
)
from sqlalchemy.orm import registry, relationship, sessionmaker

from app.config import Configuracao
from app.auth.models import Usuario
from app.categorias.models import Categoria
from app.clientes.models import Cliente
from app.compras.models import Compra, ItemCompra
from app.financeiro.models import Financeiro, FinanceiroParcela
from app.formas_pagamento.models import FormaPagamento
from app.fornecedores.models import Fornecedor
from app.produtos.models import Produto
from app.tipos_conta.models import TipoConta
from app.vendas.models import ItemVenda, Venda

# ---------------------------------------------------------------------------
# 1) Engine e sessao
# ---------------------------------------------------------------------------
# A URL vem do Singleton Configuracao (app/config.py), que le DATABASE_URL do
# .env/ambiente. Assim todos os modulos enxergam o MESMO banco.
DATABASE_URL = Configuracao().database_url

_args_conexao = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    DATABASE_URL,
    connect_args=_args_conexao,  # check_same_thread so' existe no SQLite
    pool_pre_ping=True,          # descarta conexoes mortas do pool (PostgreSQL)
    future=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False, future=True)


def get_db():
    """
    Dependencia do FastAPI (usada via Depends em cada controller.py):
    abre uma sessao no comeco da requisicao e garante que ela sempre
    fecha no final, mesmo se der erro no meio do caminho.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------------------------------------------------------------------
# 2) Esquema (tabelas)
# ---------------------------------------------------------------------------
mapper_registry = registry()
metadata: MetaData = mapper_registry.metadata

categoria_table = Table(
    "categoria", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("nome", String, nullable=False),
)

fornecedor_table = Table(
    "fornecedor", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("nome_fantasia", String, nullable=False),
    Column("razao_social", String, default=""),
    Column("cnpj", String, default=""),
)

cliente_table = Table(
    "cliente", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("nome", String, nullable=False),
    Column("cpf", String, nullable=False),
    Column("rg", String, default=""),
    Column("endereco", String, default=""),
    Column("telefone", String, default=""),
)

produto_table = Table(
    "produto", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("nome", String, nullable=False),
    Column("preco_medio", Float, default=0.0),
    Column("qtde_estoque", Integer, default=0),
    Column("valor_ultima_compra", Float, default=0.0),
    Column("valor_ultima_venda", Float, default=0.0),
    Column("categoria_id", Integer, ForeignKey("categoria.id"), nullable=False),
)

produto_fornecedor_table = Table(
    "produto_fornecedor", metadata,
    Column("produto_id", Integer, ForeignKey("produto.id"), primary_key=True),
    Column("fornecedor_id", Integer, ForeignKey("fornecedor.id"), primary_key=True),
)

forma_pagamento_table = Table(
    "forma_pagamento", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("nome", String, nullable=False),
    Column("qtde_parcela", Integer, nullable=False),
    Column("prazo", Integer, nullable=False),
    Column("avista_aprazo", Integer, nullable=False),
)

tipo_conta_table = Table(
    "tipo_conta", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("descricao", String, nullable=False),
)

compra_table = Table(
    "compra", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("data_compra", Date, nullable=False),
    Column("fornecedor_id", Integer, ForeignKey("fornecedor.id"), nullable=False),
)

item_compra_table = Table(
    "item_compra", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("compra_id", Integer, ForeignKey("compra.id"), nullable=False),
    Column("produto_id", Integer, ForeignKey("produto.id"), nullable=False),
    Column("quantidade", Integer, nullable=False),
    Column("valor_unitario", Float, nullable=False),
)

venda_table = Table(
    "venda", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("data_venda", Date, nullable=False),
    Column("cliente_id", Integer, ForeignKey("cliente.id"), nullable=False),
)

item_venda_table = Table(
    "item_venda", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("venda_id", Integer, ForeignKey("venda.id"), nullable=False),
    Column("produto_id", Integer, ForeignKey("produto.id"), nullable=False),
    Column("quantidade", Integer, nullable=False),
    Column("valor_unitario", Float, nullable=False),
)

financeiro_table = Table(
    "financeiro", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("data_conta", Date, nullable=False),
    Column("pagar_ou_receber", Integer, nullable=False),
    Column("forma_pagamento_id", Integer, ForeignKey("forma_pagamento.id"), nullable=False),
    Column("tipo_conta_id", Integer, ForeignKey("tipo_conta.id"), nullable=True),
    Column("compra_id", Integer, ForeignKey("compra.id"), nullable=True),
    Column("venda_id", Integer, ForeignKey("venda.id"), nullable=True),
)

financeiro_parcela_table = Table(
    "financeiro_parcela", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("financeiro_id", Integer, ForeignKey("financeiro.id"), nullable=False),
    Column("n_parcela", Integer, nullable=False),
    Column("data_vencimento", Date, nullable=False),
    Column("data_pagamento", Date, nullable=True),
    Column("valor_original", Float, nullable=False),
    Column("desconto", Float, default=0.0),
    Column("acrescimo", Float, default=0.0),
    Column("valor_final", Float, nullable=False),
    Column("status", Integer, default=0),
)

usuario_table = Table(
    "usuario", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("nome", String, nullable=False),
    Column("login", String, nullable=False, unique=True),
    Column("senha_hash", String, nullable=False),
    Column("perfil", String, default="FUNCIONARIO"),
)


# ---------------------------------------------------------------------------
# 3) Mapeamento (Data Mapper) - amarra as entidades de cada dominio nas tabelas
# ---------------------------------------------------------------------------
def _mapear_entidades() -> None:
    mapper_registry.map_imperatively(Categoria, categoria_table)
    mapper_registry.map_imperatively(Fornecedor, fornecedor_table)
    mapper_registry.map_imperatively(Cliente, cliente_table)
    mapper_registry.map_imperatively(Produto, produto_table)
    mapper_registry.map_imperatively(FormaPagamento, forma_pagamento_table)
    mapper_registry.map_imperatively(TipoConta, tipo_conta_table)
    mapper_registry.map_imperatively(Usuario, usuario_table)

    mapper_registry.map_imperatively(ItemCompra, item_compra_table)
    mapper_registry.map_imperatively(
        Compra, compra_table,
        properties={
            "itens": relationship(ItemCompra, cascade="all, delete-orphan",
                                   order_by=item_compra_table.c.id),
        },
    )

    mapper_registry.map_imperatively(ItemVenda, item_venda_table)
    mapper_registry.map_imperatively(
        Venda, venda_table,
        properties={
            "itens": relationship(ItemVenda, cascade="all, delete-orphan",
                                   order_by=item_venda_table.c.id),
        },
    )

    mapper_registry.map_imperatively(FinanceiroParcela, financeiro_parcela_table)
    mapper_registry.map_imperatively(
        Financeiro, financeiro_table,
        properties={
            "parcelas": relationship(FinanceiroParcela, cascade="all, delete-orphan",
                                      order_by=financeiro_parcela_table.c.n_parcela),
        },
    )


_entidades_mapeadas = False


def iniciar_banco() -> None:
    """Chamada na subida da aplicacao (ver app/main.py): mapeia as entidades
    e cria as tabelas que ainda nao existirem. E' idempotente: chamar de novo
    (ex.: criar_app() em teste) nao mapeia as classes duas vezes."""
    global _entidades_mapeadas
    if not _entidades_mapeadas:
        _mapear_entidades()
        _entidades_mapeadas = True
    metadata.create_all(engine)
