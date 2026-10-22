"""Facade: o controller fala com UM objeto; a fachada so' delega.

Testado SEM banco e SEM FastAPI: os services sao trocados por dublês.
"""
import os
import sys
from datetime import date
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.comercial.fachada import ComercialFacade  # noqa: E402
from app.comercial.repository import CategoriaRepositorio  # noqa: E402
from app.comercial.service import CadastroService, ProdutoCadastroService  # noqa: E402


def _fachada():
    return ComercialFacade(MagicMock(), MagicMock())


def test_registrar_venda_delega_ao_service_de_vendas():
    fachada = _fachada()
    with patch("app.comercial.fachada.VendaService") as Servico:
        resultado = fachada.registrar_venda(1, ["item"], 2, date(2026, 5, 2))
    Servico.return_value.registrar_venda.assert_called_once_with(1, ["item"], 2, date(2026, 5, 2))
    assert resultado is Servico.return_value.registrar_venda.return_value


def test_services_sao_criados_sob_demanda_e_reaproveitados():
    fachada = _fachada()
    with patch("app.comercial.fachada.RelatorioService") as Servico:
        fachada.relatorio_vendas()
        fachada.relatorio_compras()
    assert Servico.call_count == 1  # lazy + cache: um unico RelatorioService


def test_todos_os_services_dividem_a_mesma_uow_e_fabrica():
    uow, fabrica = MagicMock(), MagicMock()
    fachada = ComercialFacade(uow, fabrica)
    with patch("app.comercial.fachada.CompraService") as Compra, \
         patch("app.comercial.fachada.FinanceiroService") as Financeiro:
        fachada.registrar_compra(1, [], 1)
        fachada.dar_baixa_em_parcela(5)
    Compra.assert_called_once_with(uow, fabrica)
    Financeiro.assert_called_once_with(uow, fabrica)


def test_cadastro_devolve_a_variante_certa():
    fachada = _fachada()
    assert type(fachada.cadastro(CategoriaRepositorio)) is CadastroService
    assert type(fachada.cadastro(CategoriaRepositorio, ProdutoCadastroService)) is ProdutoCadastroService


if __name__ == "__main__":
    for nome, funcao in sorted(list(globals().items())):
        if nome.startswith("test_"):
            funcao()
            print("ok:", nome)
    print("OK - Facade testada sem banco")
