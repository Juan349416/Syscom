"""Unit of Work de verdade, contra um banco real (SQLite temporario):
se algo falha no MEIO de uma venda, nada pode ficar gravado - nem a venda,
nem a baixa de estoque. Rode com:  python testes/test_atomicidade.py"""
import os
import sys
import tempfile
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import Configuracao  # noqa: E402

Configuracao().database_url = os.getenv("TEST_DATABASE_URL") or (
    "sqlite:///" + os.path.join(tempfile.mkdtemp(), "atomicidade.db"))

from app.arquitetura.unit_of_work.unidade_de_trabalho import UnidadeDeTrabalho  # noqa: E402
from app.comportamentais.observer.assinantes import registrar_assinantes_padrao  # noqa: E402
from app.criacionais.factory_method.criador_de_conta import CriadorDeContaAReceber  # noqa: E402
from app.criacionais.factory_method.fabrica_de_repositorios import FabricaSQLAlchemy  # noqa: E402
from app.database import SessionLocal, engine, iniciar_banco, metadata  # noqa: E402
from app.dominios.categorias.models import Categoria  # noqa: E402
from app.dominios.clientes.models import Cliente  # noqa: E402
from app.dominios.formas_pagamento.models import FormaPagamento  # noqa: E402
from app.dominios.produtos.models import Produto  # noqa: E402
from app.dominios.vendas.models import ItemVenda  # noqa: E402
from app.dominios.vendas.service import VendaService  # noqa: E402


class CriadorQueQuebra(CriadorDeContaAReceber):
    def criar(self, *args, **kwargs):
        raise RuntimeError("falha no meio da venda, depois de baixar o estoque")


def _servico(sessao, criador=None):
    return VendaService(UnidadeDeTrabalho(sessao), FabricaSQLAlchemy(sessao), criador_de_conta=criador)


def _limpar_banco():
    """Os testes de integracao dividem o mesmo banco quando rodam no mesmo
    processo (pytest): este deixa tudo como encontrou, vazio."""
    metadata.drop_all(engine)
    metadata.create_all(engine)


def executar():
    iniciar_banco()
    _limpar_banco()
    try:
        _executar()
    finally:
        _limpar_banco()


def _executar():
    registrar_assinantes_padrao()
    sessao = SessionLocal()
    uow = UnidadeDeTrabalho(sessao)
    fabrica = FabricaSQLAlchemy(sessao)
    with uow:
        categoria = fabrica.categorias().adicionar(Categoria(nome="Bebidas"))
        cliente = fabrica.clientes().adicionar(Cliente(nome="Juan", cpf="111"))
        forma = fabrica.formas_pagamento().adicionar(
            FormaPagamento(nome="Dinheiro", qtde_parcela=1, prazo=0, avista_aprazo=0))
        produto = fabrica.produtos().adicionar(Produto(nome="Cafe", categoria_id=categoria.id, qtde_estoque=10))
    ids = (cliente.id, forma.id, produto.id)

    def pedido():
        return [ItemVenda(produto_id=ids[2], quantidade=4, valor_unitario=35.0)]

    # 1) falha NO MEIO da transacao -> rollback total
    try:
        _servico(sessao, CriadorQueQuebra()).registrar_venda(ids[0], pedido(), ids[1], date(2026, 5, 2))
    except RuntimeError:
        pass
    else:
        raise AssertionError("a falha simulada deveria ter estourado")
    sessao.expire_all()
    assert fabrica.produtos().buscar_por_id(ids[2]).qtde_estoque == 10, "estoque baixou sem a venda existir"
    assert fabrica.vendas().listar() == [], "ficou uma venda pela metade"
    assert fabrica.financeiros().listar() == []

    # 2) sem falha -> tudo entra junto
    venda = _servico(sessao).registrar_venda(ids[0], pedido(), ids[1], date(2026, 5, 2))
    sessao.expire_all()
    assert fabrica.produtos().buscar_por_id(ids[2]).qtde_estoque == 6
    assert [v.id for v in fabrica.vendas().listar()] == [venda.id]
    assert len(fabrica.financeiros().listar()) == 1
    sessao.close()


def test_venda_e_atomica():
    executar()


if __name__ == "__main__":
    executar()
    print("OK - rollback total na falha, commit total no sucesso")
