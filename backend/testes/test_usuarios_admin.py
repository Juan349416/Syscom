"""RF015: so' o ADMIN cadastra usuarios (a regra mora no servidor, nao no app).

Rode com:  poetry run pytest -q   (ou  python testes/test_usuarios_admin.py)
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import Configuracao  # noqa: E402

config = Configuracao()
config.database_url = os.getenv("TEST_DATABASE_URL") or (
    "sqlite:///" + os.path.join(tempfile.mkdtemp(), "teste_usuarios.db"))

from fastapi.testclient import TestClient  # noqa: E402
from app.main import criar_app  # noqa: E402


def _login(cliente, login, senha):
    resposta = cliente.post("/auth/login", data={"username": login, "password": senha})
    assert resposta.status_code == 200, resposta.text
    return {"Authorization": f"Bearer {resposta.json()['access_token']}"}


def executar():
    cliente = TestClient(criar_app())
    with cliente:
        admin = _login(cliente, "admin", "admin123")
        novo = {"nome": "Ana Silva", "login": "ana", "senha": "senha123", "perfil": "FUNCIONARIO"}

        # sem token -> 401
        assert cliente.post("/auth/usuarios", json=novo).status_code == 401

        # admin cadastra -> 201, e a resposta nao expoe senha nem hash
        criado = cliente.post("/auth/usuarios", json=novo, headers=admin)
        assert criado.status_code == 201, criado.text
        assert criado.json()["perfil"] == "FUNCIONARIO"
        assert "senha" not in criado.json() and "senha_hash" not in criado.json()

        # login repetido -> 409
        assert cliente.post("/auth/usuarios", json=novo, headers=admin).status_code == 409

        # perfil fora da lista / senha curta -> 422
        assert cliente.post("/auth/usuarios", headers=admin,
                            json={**novo, "login": "x1", "perfil": "ROOT"}).status_code == 422
        assert cliente.post("/auth/usuarios", headers=admin,
                            json={**novo, "login": "x2", "senha": "123"}).status_code == 422

        # funcionario logado NAO cadastra nem lista -> 403
        func = _login(cliente, "ana", "senha123")
        outro = {**novo, "login": "joao", "nome": "Joao Souza"}
        assert cliente.post("/auth/usuarios", json=outro, headers=func).status_code == 403
        assert cliente.get("/auth/usuarios", headers=func).status_code == 403

        # admin lista
        lista = cliente.get("/auth/usuarios", headers=admin)
        assert lista.status_code == 200
        assert {"admin", "ana"} <= {u["login"] for u in lista.json()}

        # um admin novo tambem pode cadastrar
        assert cliente.post("/auth/usuarios", headers=admin,
                            json={**novo, "login": "chefe_geral", "perfil": "ADMIN"}).status_code == 201
        chefe = _login(cliente, "chefe_geral", "senha123")
        assert cliente.post("/auth/usuarios", json=outro, headers=chefe).status_code == 201


def test_so_admin_cadastra_usuario():
    executar()


if __name__ == "__main__":
    executar()
    print("OK")
