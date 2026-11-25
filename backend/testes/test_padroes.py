"""Um teste por padrao de projeto - todos SEM banco, SEM FastAPI e SEM rede,
em milissegundos. Antes da reorganizacao isto era impossivel: as regras
estavam coladas em Services que so' funcionavam com uma `Session` viva.

Rode com:  poetry run pytest -q   (ou  python testes/test_padroes.py)
"""
import logging
import os
import sys
from datetime import date
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.arquitetura.repository.base import Repositorio, intervalo_do_mes  # noqa: E402
from app.arquitetura.service_layer.cadastro_service import CadastroService  # noqa: E402
from app.arquitetura.unit_of_work.unidade_de_trabalho import UnidadeDeTrabalho  # noqa: E402
from app.comportamentais.chain_of_responsibility.base import Elo, encadear  # noqa: E402
from app.comportamentais.chain_of_responsibility.venda import (  # noqa: E402
    ContextoDeVenda, montar_corrente_de_venda,
)
from app.comportamentais.observer.assinantes import AssinanteDeEstoqueBaixo  # noqa: E402
from app.comportamentais.observer.eventos import (  # noqa: E402
    VENDA_REGISTRADA, Assinante, Evento, PublicadorDeEventos,
)
from app.comportamentais.strategy.parcelamento import (  # noqa: E402
    PagamentoAPrazo, PagamentoAVista, escolher_estrategia_de_parcelamento,
)
from app.comportamentais.strategy.senha import HashSha256  # noqa: E402
from app.criacionais.factory_method.criador_de_conta import (  # noqa: E402
    CriadorDeContaAPagar, CriadorDeContaAReceber,
)
from app.criacionais.factory_method.fabrica_de_repositorios import (  # noqa: E402
    FabricaDeRepositorios, FabricaSQLAlchemy,
)
from app.dominios.formas_pagamento.models import FormaPagamento  # noqa: E402
from app.dominios.produtos.models import Produto  # noqa: E402
from app.dominios.produtos.repository import ProdutoRepositorio  # noqa: E402
from app.dominios.vendas.models import ItemVenda  # noqa: E402
from app.estruturais.adapter.exportadores import AdaptadorCsv, AdaptadorJson, exportador_para  # noqa: E402
from app.estruturais.composite.relatorio import (  # noqa: E402
    FolhaDeRelatorio, RelatorioComposto,
)
from app.estruturais.decorator.repositorio_com_log import RepositorioComLog  # noqa: E402
from app.estruturais.facade.comercial_facade import ComercialFacade  # noqa: E402
from app.nucleo.erros import (  # noqa: E402
    EstoqueInsuficienteError, LimiteVendasCpfError, NaoEncontradoError, RegraDeNegocioError,
)

A_VISTA = FormaPagamento(nome="Dinheiro", qtde_parcela=1, prazo=0, avista_aprazo=0, id=1)
TRES_X = FormaPagamento(nome="3x", qtde_parcela=3, prazo=30, avista_aprazo=1, id=2)


# ===========================================================================
# CRIACIONAIS
# ===========================================================================
def test_factory_method_conta_a_pagar_aponta_para_a_compra():
    conta = CriadorDeContaAPagar().criar(date(2026, 5, 2), A_VISTA, 250.0, origem_id=7)
    assert conta.pagar_ou_receber == 0 and conta.compra_id == 7 and conta.venda_id is None
    assert conta.valor_total == 250.0


def test_factory_method_conta_a_receber_aponta_para_a_venda():
    conta = CriadorDeContaAReceber().criar(date(2026, 5, 2), TRES_X, 250.0, origem_id=9)
    assert conta.pagar_ou_receber == 1 and conta.venda_id == 9 and conta.compra_id is None
    assert len(conta.parcelas) == 3


def test_factory_method_recusa_valor_zerado():
    try:
        CriadorDeContaAPagar().criar(date(2026, 5, 2), A_VISTA, 0.0, origem_id=1)
    except RegraDeNegocioError:
        return
    raise AssertionError("conta sem valor deveria ser recusada")


def test_factory_method_da_fabrica_reaproveita_o_repositorio_na_mesma_sessao():
    fabrica = FabricaSQLAlchemy(MagicMock())
    assert isinstance(fabrica, FabricaDeRepositorios)
    assert fabrica.produtos() is fabrica.produtos()           # mesma sessao, mesmo objeto
    assert isinstance(fabrica.produtos(), ProdutoRepositorio)


# ===========================================================================
# ESTRUTURAIS
# ===========================================================================
class _FolhaFalsa(FolhaDeRelatorio):
    def __init__(self, titulo, valores, sinal):
        super().__init__(titulo, None, None)
        self._valores, self.sinal = valores, sinal

    def _carregar(self):
        return [{"id": i, "data": None, "descricao": "x", "valor": v} for i, v in enumerate(self._valores)]


def test_composite_trata_folha_e_composto_do_mesmo_jeito():
    vendas = _FolhaFalsa("Vendas", [100.0, 50.0], +1)
    compras = _FolhaFalsa("Compras", [40.0], -1)
    movimento = RelatorioComposto("Movimento", vendas, compras)
    raiz = RelatorioComposto("Raiz", movimento, _FolhaFalsa("Extra", [5.0], +1))

    assert vendas.total() == 150.0 and compras.total() == -40.0       # folhas
    assert movimento.total() == 110.0 and raiz.total() == 115.0        # compostos, recursivo
    assert len(raiz.linhas()) == 4                                      # 2 + 1 + 1
    assert [s["titulo"] for s in raiz.para_dict()["secoes"]] == ["Movimento", "Extra"]


def test_composite_permite_adicionar_e_remover_filhos():
    raiz = RelatorioComposto("Raiz")
    filho = _FolhaFalsa("A", [10.0], +1)
    raiz.adicionar(filho)
    assert raiz.total() == 10.0
    raiz.remover(filho)
    assert raiz.total() == 0.0


def test_adapter_csv_e_json_falam_a_mesma_interface():
    colunas = ("secao", "valor")
    linhas = [{"secao": "Vendas", "valor": 10.5, "ignorada": 1}]
    csv = AdaptadorCsv().exportar("T", colunas, linhas).decode("utf-8-sig")
    assert csv.splitlines() == ["secao;valor", "Vendas;10.5"]
    assert '"valor": 10.5' in AdaptadorJson().exportar("T", colunas, linhas).decode()
    assert isinstance(exportador_para("CSV"), AdaptadorCsv)


def test_adapter_recusa_formato_desconhecido():
    try:
        exportador_para("pdf")
    except RegraDeNegocioError:
        return
    raise AssertionError("pdf ainda nao tem adaptador")


def test_decorator_registra_a_chamada_e_delega_sem_mudar_o_resultado(caplog=None):
    interno = MagicMock(spec=ProdutoRepositorio)
    interno.buscar_por_id.return_value = "produto"
    interno.contar_vendas_do_mes_por_cpf = MagicMock(return_value=2)   # metodo especifico do dominio
    decorado = RepositorioComLog(interno)

    assert isinstance(decorado, Repositorio)                           # mesma interface
    with patch("app.estruturais.decorator.repositorio_com_log.log") as log:
        assert decorado.buscar_por_id(3) == "produto"
        assert decorado.contar_vendas_do_mes_por_cpf("1", "2026-05") == 2   # via __getattr__
    interno.buscar_por_id.assert_called_once_with(3)
    assert log.info.call_count == 2


def test_facade_delega_e_cria_services_sob_demanda_sobre_a_mesma_uow():
    uow, fabrica, publicador = MagicMock(), MagicMock(), MagicMock()
    fachada = ComercialFacade(uow, fabrica, publicador)
    with patch("app.estruturais.facade.comercial_facade.VendaService") as Venda, \
         patch("app.estruturais.facade.comercial_facade.RelatorioService") as Relatorio:
        resultado = fachada.registrar_venda(1, ["item"], 2, date(2026, 5, 2))
        fachada.relatorio_vendas()
        fachada.relatorio_compras()
    Venda.return_value.registrar_venda.assert_called_once_with(1, ["item"], 2, date(2026, 5, 2))
    assert resultado is Venda.return_value.registrar_venda.return_value
    Venda.assert_called_once_with(uow, fabrica, publicador)
    assert Relatorio.call_count == 1                                    # lazy + cache


# ===========================================================================
# COMPORTAMENTAIS
# ===========================================================================
def test_strategy_de_parcelamento_escolhe_a_politica_certa():
    assert isinstance(escolher_estrategia_de_parcelamento(A_VISTA), PagamentoAVista)
    assert isinstance(escolher_estrategia_de_parcelamento(TRES_X), PagamentoAPrazo)


def test_strategy_de_parcelamento_nao_perde_centavos():
    """100,00 em 3x nao da' divisao exata: a sobra vai para a ultima parcela."""
    parcelas = PagamentoAPrazo().gerar_parcelas(date(2026, 1, 10), 100.0, TRES_X)
    assert [p.valor_original for p in parcelas] == [33.33, 33.33, 33.34]
    assert [p.data_vencimento for p in parcelas] == [date(2026, 2, 9), date(2026, 3, 11), date(2026, 4, 10)]


def test_strategy_de_senha():
    senhas = HashSha256()
    hash_ = senhas.gerar_hash("admin123")
    assert senhas.conferir("admin123", hash_) and not senhas.conferir("errada", hash_)
    assert "admin123" not in hash_


def test_strategy_pode_ser_trocada_por_injecao():
    class SempreEmDuas(PagamentoAVista):
        def gerar_parcelas(self, data_base, valor_total, forma):
            return self._montar([(1, data_base), (2, data_base)], valor_total)

    criador = CriadorDeContaAReceber(seletor=lambda forma: SempreEmDuas())
    assert len(criador.criar(date(2026, 1, 1), A_VISTA, 10.0, 1).parcelas) == 2


class _RepoFalso:
    def __init__(self, itens=None, **respostas):
        self._itens, self._respostas = itens or {}, respostas

    def buscar_por_id(self, id_):
        return self._itens.get(id_)

    def contar_vendas_do_mes_por_cpf(self, cpf, ano_mes):
        return self._respostas.get("vendas_no_mes", 0)


class _FabricaFalsa:
    """Uma fabrica de repositorios EM MEMORIA - so' possivel porque o Service
    pede os repositorios a uma Fabrica abstrata (Factory Method)."""

    def __init__(self, estoque=10, vendas_no_mes=0):
        self._produto = Produto(nome="Cafe", categoria_id=1, qtde_estoque=estoque, id=1)
        self._cliente = MagicMock(cpf="123")
        self._vendas = vendas_no_mes

    def clientes(self):
        return _RepoFalso({1: self._cliente})

    def vendas(self):
        return _RepoFalso(vendas_no_mes=self._vendas)

    def formas_pagamento(self):
        return _RepoFalso({1: A_VISTA})

    def produtos(self):
        return _RepoFalso({1: self._produto})


def _contexto(fabrica, quantidade=1, cliente_id=1):
    return ContextoDeVenda(fabrica=fabrica, itens=[ItemVenda(produto_id=1, quantidade=quantidade, valor_unitario=5.0)],
                           forma_pagamento_id=1, data=date(2026, 5, 2), cliente_id=cliente_id)


def test_chain_deixa_passar_venda_valida_e_preenche_o_contexto():
    contexto = _contexto(_FabricaFalsa())
    montar_corrente_de_venda().validar(contexto)
    assert contexto.cliente is not None and contexto.forma_pagamento is A_VISTA and 1 in contexto.produtos


def test_chain_cada_elo_recusa_pelo_proprio_motivo():
    casos = [
        (_contexto(_FabricaFalsa(), cliente_id=99), NaoEncontradoError),
        (_contexto(_FabricaFalsa(vendas_no_mes=3)), LimiteVendasCpfError),
        (_contexto(_FabricaFalsa(estoque=2), quantidade=5), EstoqueInsuficienteError),
    ]
    for contexto, erro_esperado in casos:
        try:
            montar_corrente_de_venda().validar(contexto)
        except erro_esperado:
            continue
        raise AssertionError(f"deveria levantar {erro_esperado.__name__}")


def test_chain_regra_nova_e_so_um_elo_novo():
    class SemVendaAoDomingo(Elo):
        def _checar(self, contexto):
            if contexto.data.weekday() == 6:
                raise RegraDeNegocioError("Nao vendemos aos domingos.")

    corrente = encadear(SemVendaAoDomingo(), *[montar_corrente_de_venda()])
    contexto = _contexto(_FabricaFalsa())
    contexto.data = date(2026, 5, 3)  # domingo
    try:
        corrente.validar(contexto)
    except RegraDeNegocioError:
        return
    raise AssertionError("o elo novo deveria ter recusado")


def test_observer_o_service_anuncia_e_quem_se_inscreveu_reage():
    publicador = PublicadorDeEventos()
    publicador.limpar()

    class Espiao(Assinante):
        recebidos = []

        def notificar(self, evento):
            self.recebidos.append(evento.nome)

    class Quebrado(Assinante):
        def notificar(self, evento):
            raise RuntimeError("falhei")

    espiao = Espiao()
    publicador.inscrever(VENDA_REGISTRADA, Quebrado())    # um assinante quebrado...
    publicador.inscrever(VENDA_REGISTRADA, espiao)        # ...nao derruba os outros
    publicador.publicar(Evento(VENDA_REGISTRADA, {"venda_id": 1}))
    assert espiao.recebidos == [VENDA_REGISTRADA]
    publicador.limpar()


def test_observer_alerta_de_estoque_baixo():
    produto = Produto(nome="Cafe", categoria_id=1, qtde_estoque=2)
    with patch("app.comportamentais.observer.assinantes.log") as log:
        AssinanteDeEstoqueBaixo(minimo=5).notificar(Evento(VENDA_REGISTRADA, {"produtos_afetados": [produto]}))
    assert log.warning.call_count == 1


# ===========================================================================
# DE ARQUITETURA
# ===========================================================================
def test_unit_of_work_commita_no_sucesso_e_desfaz_na_falha():
    sessao = MagicMock()
    with UnidadeDeTrabalho(sessao):
        pass
    sessao.commit.assert_called_once()
    sessao.rollback.assert_not_called()

    sessao = MagicMock()
    try:
        with UnidadeDeTrabalho(sessao):
            raise ValueError("estourou no meio da venda")
    except ValueError:
        pass
    sessao.rollback.assert_called_once()
    sessao.commit.assert_not_called()


def test_unit_of_work_aninhada_so_commita_no_with_mais_externo():
    sessao = MagicMock()
    uow = UnidadeDeTrabalho(sessao)
    with uow:
        with uow:
            pass
        sessao.commit.assert_not_called()
    sessao.commit.assert_called_once()


def test_service_layer_cadastro_usa_template_method_e_uow():
    class _Repo(Repositorio):
        def __init__(self):
            self.dados = {}

        def adicionar(self, e):
            e.id = len(self.dados) + 1
            self.dados[e.id] = e
            return e

        def buscar_por_id(self, i):
            return self.dados.get(i)

        def listar_todos(self):
            return list(self.dados.values())

        def excluir(self, i):
            self.dados.pop(i, None)

    repo, uow = _Repo(), MagicMock()
    fabrica = MagicMock()
    fabrica.criar.return_value = repo

    class Servico(CadastroService):
        tipo_repositorio = _Repo
        rotulo = "Coisa"

        def validar_antes_de_criar(self, entidade):          # o gancho do Template Method
            if not entidade.nome:
                raise RegraDeNegocioError("nome obrigatorio")

    servico = Servico(uow, fabrica)
    criado = servico.criar(MagicMock(nome="a", id=None))
    assert servico.buscar(criado.id) is criado and servico.listar() == [criado]
    uow.__enter__.assert_called()                             # gravou dentro da Unit of Work
    try:
        servico.criar(MagicMock(nome=""))
    except RegraDeNegocioError:
        pass
    else:
        raise AssertionError("o gancho deveria recusar")
    try:
        servico.buscar(999)
    except NaoEncontradoError as erro:
        assert "Coisa" in str(erro)


def test_repository_intervalo_do_mes():
    assert intervalo_do_mes("2026-12") == (date(2026, 12, 1), date(2027, 1, 1))


def test_injecao_de_dependencia_troca_um_elo_da_arvore_sem_tocar_no_resto():
    """Troca o elo `get_fachada` por um dublê: o controller de vendas roda sem banco."""
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from app.arquitetura.injecao_dependencia.providers import get_fachada, get_usuario_logado
    from app.dominios.vendas.controller import router
    from app.dominios.vendas.models import Venda

    falsa = MagicMock()
    falsa.registrar_venda.return_value = Venda(cliente_id=1, data_venda=date(2026, 5, 2),
                                               itens=[ItemVenda(produto_id=1, quantidade=2, valor_unitario=5.0, id=1)], id=7)
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_fachada] = lambda: falsa
    app.dependency_overrides[get_usuario_logado] = lambda: MagicMock()

    resposta = TestClient(app).post("/vendas", json={
        "cliente_id": 1, "forma_pagamento_id": 1,
        "itens": [{"produto_id": 1, "quantidade": 2, "valor_unitario": 5.0}]})
    assert resposta.status_code == 201, resposta.text
    assert resposta.json()["id"] == 7 and resposta.json()["valor_total"] == 10.0
    falsa.registrar_venda.assert_called_once()


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    total = 0
    for nome, funcao in sorted(list(globals().items())):
        if nome.startswith("test_"):
            funcao()
            total += 1
            print("ok:", nome)
    print(f"OK - {total} testes de padroes, sem banco")
