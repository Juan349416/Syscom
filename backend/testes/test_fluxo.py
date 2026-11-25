"""Teste de fumaca: exercita o caminho inteiro (login -> cadastros ->
compra -> venda -> baixa -> relatorios) contra um banco temporario.

Rode com:  poetry run pytest -q   (ou  python testes/test_fluxo.py)
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import Configuracao  # noqa: E402

config = Configuracao()
# Por padrao roda num SQLite temporario. Para rodar contra PostgreSQL:
#   TEST_DATABASE_URL=postgresql+psycopg2://user:senha@localhost/banco_de_teste pytest
config.database_url = os.getenv("TEST_DATABASE_URL") or (
    "sqlite:///" + os.path.join(tempfile.mkdtemp(), "teste.db"))

from fastapi.testclient import TestClient  # noqa: E402
from app.main import criar_app  # noqa: E402


def executar():
    cliente = TestClient(criar_app())
    with cliente:  # dispara o evento de startup (cria o admin)
        # --- login (RF015) ---
        resposta = cliente.post("/auth/login", data={"username": "admin", "password": "admin123"})
        assert resposta.status_code == 200, resposta.text
        cabecalho = {"Authorization": f"Bearer {resposta.json()['access_token']}"}

        # sem token -> 401 (RNF-S001)
        assert cliente.get("/produtos").status_code == 401

        # --- cadastros (RF001-RF005) ---
        categoria = cliente.post("/categorias", json={"nome": "Bebidas"}, headers=cabecalho).json()
        fornecedor = cliente.post("/fornecedores", json={"nome_fantasia": "Distribuidora X"},
                                  headers=cabecalho).json()
        cliente_final = cliente.post("/clientes", json={"nome": "Juan", "cpf": "12345678900"},
                                     headers=cabecalho).json()
        produto = cliente.post("/produtos", json={"nome": "Cafe", "categoria_id": categoria["id"]},
                               headers=cabecalho).json()

        # RF005: categoria inexistente e' recusada
        erro = cliente.post("/produtos", json={"nome": "Nada", "categoria_id": 999}, headers=cabecalho)
        assert erro.status_code == 404, erro.text

        avista = cliente.post("/formas-pagamento",
                              json={"nome": "Dinheiro", "qtde_parcela": 1, "prazo": 0,
                                    "avista_aprazo": 0}, headers=cabecalho).json()
        aprazo = cliente.post("/formas-pagamento",
                              json={"nome": "3x", "qtde_parcela": 3, "prazo": 30,
                                    "avista_aprazo": 1}, headers=cabecalho).json()

        # --- compra (RF007/RF009): Builder + Strategy a prazo ---
        compra = cliente.post("/compras", json={
            "fornecedor_id": fornecedor["id"], "forma_pagamento_id": aprazo["id"],
            "itens": [{"produto_id": produto["id"], "quantidade": 10, "valor_unitario": 20.0}],
        }, headers=cabecalho)
        assert compra.status_code == 201, compra.text
        assert compra.json()["valor_total"] == 200.0

        contas = cliente.get("/financeiro/contas?pagar_ou_receber=0", headers=cabecalho).json()
        assert len(contas[0]["parcelas"]) == 3, contas  # Strategy a prazo
        assert round(sum(p["valor_original"] for p in contas[0]["parcelas"]), 2) == 200.0

        # estoque subiu (RNF-P002)
        atual = cliente.get(f"/produtos/{produto['id']}", headers=cabecalho).json()
        assert atual["qtde_estoque"] == 10 and atual["preco_medio"] == 20.0

        # --- venda (RF006/RF010): corrente de validacao ---
        venda = cliente.post("/vendas", json={
            "cliente_id": cliente_final["id"], "forma_pagamento_id": avista["id"],
            "itens": [{"produto_id": produto["id"], "quantidade": 4, "valor_unitario": 35.0}],
        }, headers=cabecalho)
        assert venda.status_code == 201, venda.text

        contas_receber = cliente.get("/financeiro/contas?pagar_ou_receber=1", headers=cabecalho).json()
        assert len(contas_receber[0]["parcelas"]) == 1  # Strategy a vista

        # RNF-P003: estoque insuficiente -> 409
        estouro = cliente.post("/vendas", json={
            "cliente_id": cliente_final["id"], "forma_pagamento_id": avista["id"],
            "itens": [{"produto_id": produto["id"], "quantidade": 999, "valor_unitario": 35.0}],
        }, headers=cabecalho)
        assert estouro.status_code == 409, estouro.text

        # RNF-P004: limite de vendas por CPF no mes (limite = 3)
        for _ in range(2):
            ok = cliente.post("/vendas", json={
                "cliente_id": cliente_final["id"], "forma_pagamento_id": avista["id"],
                "itens": [{"produto_id": produto["id"], "quantidade": 1, "valor_unitario": 35.0}],
            }, headers=cabecalho)
            assert ok.status_code == 201, ok.text
        quarta = cliente.post("/vendas", json={
            "cliente_id": cliente_final["id"], "forma_pagamento_id": avista["id"],
            "itens": [{"produto_id": produto["id"], "quantidade": 1, "valor_unitario": 35.0}],
        }, headers=cabecalho)
        assert quarta.status_code == 409 and "limite" in quarta.json()["detail"].lower()

        # --- baixa de parcela (RF011) ---
        id_parcela = contas_receber[0]["parcelas"][0]["id"]
        baixa = cliente.post(f"/financeiro/parcelas/{id_parcela}/baixa", json={}, headers=cabecalho)
        assert baixa.status_code == 200 and baixa.json()["status"] == 1, baixa.text
        # baixar de novo e' recusado
        assert cliente.post(f"/financeiro/parcelas/{id_parcela}/baixa", json={},
                            headers=cabecalho).status_code == 409

        # --- relatorios (RF012/RF013) ---
        assert len(cliente.get("/relatorios/vendas", headers=cabecalho).json()) == 3
        assert len(cliente.get("/relatorios/compras", headers=cabecalho).json()) == 1

        # --- COMPOSITE: relatorio consolidado = (vendas - compras) + (a receber - a pagar) ---
        consolidado = cliente.get("/relatorios/consolidado", headers=cabecalho)
        assert consolidado.status_code == 200, consolidado.text
        arvore = consolidado.json()
        assert [s["titulo"] for s in arvore["secoes"]] == ["Movimento do periodo", "Pendencias financeiras"]
        movimento, pendencias = arvore["secoes"]
        assert movimento["total"] == 10.0      # 210 de vendas - 200 de compras
        assert pendencias["total"] == -130.0   # 70 a receber (1 parcela ja baixada) - 200 a pagar
        assert arvore["total"] == -120.0

        # --- ADAPTER: exportacao em CSV e JSON, e formato desconhecido recusado ---
        csv = cliente.get("/relatorios/exportar?relatorio=vendas&formato=csv", headers=cabecalho)
        assert csv.status_code == 200 and csv.headers["content-type"].startswith("text/csv")
        assert csv.content.decode("utf-8-sig").splitlines()[0] == "secao;id;data;descricao;valor"
        assert len(csv.content.decode("utf-8-sig").splitlines()) == 4  # cabecalho + 3 vendas
        assert cliente.get("/relatorios/exportar?formato=json", headers=cabecalho).status_code == 200
        assert cliente.get("/relatorios/exportar?formato=pdf", headers=cabecalho).status_code == 409

        # --- RF015: funcionario nao cadastra usuario ---
        novo = cliente.post("/auth/usuarios", json={"nome": "Maria", "login": "maria",
                                                    "senha": "senha123", "perfil": "FUNCIONARIO"},
                            headers=cabecalho)
        assert novo.status_code == 201, novo.text
        token_maria = cliente.post("/auth/login",
                                   data={"username": "maria", "password": "senha123"}).json()
        cab_maria = {"Authorization": f"Bearer {token_maria['access_token']}"}
        assert cliente.post("/auth/usuarios", json={"nome": "Jose", "login": "jose",
                                                    "senha": "senha123", "perfil": "FUNCIONARIO"},
                            headers=cab_maria).status_code == 403

    print("OK - todos os fluxos passaram")


def test_fluxo_completo():
    executar()


if __name__ == "__main__":
    executar()
