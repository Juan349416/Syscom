"""Configuracao do pytest: nenhum teste toca no banco real.

Define, ANTES de qualquer import de `app`, um SQLite temporario como
DATABASE_URL. (Os testes de fluxo ainda podem apontar para outro banco com
TEST_DATABASE_URL - veja test_fluxo.py.)"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "pytest.db")
