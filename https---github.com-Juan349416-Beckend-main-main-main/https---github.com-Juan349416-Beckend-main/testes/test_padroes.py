"""O melhor argumento a favor dos padroes: estas regras de negocio sao
testadas SEM banco, SEM FastAPI e SEM rede -- em milissegundos.

Antes do refactor isso era impossivel: o calculo das parcelas estava preso
dentro de `Financeiro.gerar`, chamado de dentro de um Service que so'
funcionava com uma `Session` viva.
"""
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.comercial.builders import FinanceiroBuilder  # noqa: E402
from app.comercial.erros import EstoqueInsuficienteError, RegraDeNegocioError  # noqa: E402
from app.comercial.estrategias import (  # noqa: E402
    HashSha256, PagamentoAPrazo, PagamentoAVista, SeletorDeParcelamento,
)
from app.comercial.models import PAGAR, RECEBER, FormaPagamento, Produto  # noqa: E402


def test_strategy_escolhe_a_politica_certa():
    assert isinstance(SeletorDeParcelamento.escolher(
        FormaPagamento(nome="Dinheiro", qtde_parcela=1, prazo=0, avista_aprazo=0, id=1)
    ), PagamentoAVista)
    assert isinstance(SeletorDeParcelamento.escolher(
        FormaPagamento(nome="3x", qtde_parcela=3, prazo=30, avista_aprazo=1, id=2)
    ), PagamentoAPrazo)


def test_parcelamento_nao_perde_centavos():
    """100,00 em 3x nao da' divisao exata: a sobra vai para a ultima parcela."""
    forma = FormaPagamento(nome="3x", qtde_parcela=3, prazo=30, avista_aprazo=1, id=2)
    parcelas = PagamentoAPrazo().gerar_parcelas(date(2026, 1, 10), 100.0, forma)
    assert [p.valor_original for p in parcelas] == [33.33, 33.33, 33.34]
    assert [p.data_vencimento for p in parcelas] == [
        date(2026, 2, 9), date(2026, 3, 11), date(2026, 4, 10),
    ]


def test_builder_monta_conta_a_receber():
    forma = FormaPagamento(nome="Dinheiro", qtde_parcela=1, prazo=0, avista_aprazo=0, id=1)
    financeiro = (FinanceiroBuilder()
                  .na_data(date(2026, 5, 2))
                  .a_receber()
                  .com_forma_de_pagamento(forma)
                  .no_valor(250.0)
                  .originado_da_venda(7)
                  .construir())
    assert financeiro.pagar_ou_receber == RECEBER
    assert financeiro.venda_id == 7 and financeiro.compra_id is None
    assert len(financeiro.parcelas) == 1 and financeiro.valor_total == 250.0


def test_builder_recusa_montagem_incompleta():
    try:
        FinanceiroBuilder().a_pagar().no_valor(10.0).construir()
    except RegraDeNegocioError:
        return
    raise AssertionError("deveria ter recusado: faltou data e forma de pagamento")


def test_regras_dentro_da_entidade():
    produto = Produto(nome="Cafe", categoria_id=1, qtde_estoque=3)
    assert produto.pode_vender(3) and not produto.pode_vender(4)  # RNF-P003
    produto.registrar_compra(10, 20.0)                            # RNF-P002/P007
    assert produto.qtde_estoque == 13 and produto.preco_medio == 20.0


def test_strategy_de_senha():
    senhas = HashSha256()
    hash_ = senhas.gerar_hash("admin123")
    assert senhas.conferir("admin123", hash_)
    assert not senhas.conferir("errada", hash_)
    assert "admin123" not in hash_  # a senha nunca e' guardada


if __name__ == "__main__":
    for nome, funcao in sorted(list(globals().items())):
        if nome.startswith("test_"):
            funcao()
            print("ok:", nome)
    print("OK - regras de negocio testadas sem banco")
