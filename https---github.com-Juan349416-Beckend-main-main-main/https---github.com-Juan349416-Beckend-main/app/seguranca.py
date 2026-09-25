"""O que a aplicacao inteira usa para reconhecer quem esta' falando com ela.
Tres pecas, e nenhuma delas pertence a uma funcionalidade so' -- por isso o
arquivo mora em app/, ao lado do database.py, e nao dentro de usuarios/:
- a SENHA nunca e' guardada. Guarda-se um hash dela, e na hora do login
  compara-se hash com hash;
- o TOKEN e' o cracha' que o login entrega. Qualquer um le o que esta'
  escrito nele; ninguem consegue falsificar, porque ele vem assinado com a
  SECRET_KEY -- que so' o servidor conhece;
- o get_current_user e' o porteiro. A rota que o pede so' roda com um
  cracha' valido na mao.
"""
import os
from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from dotenv import load_dotenv
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .database import get_db
from .usuarios import repository as usuarios_repository
from .usuarios.erros import CredenciaisInvalidas
load_dotenv()
# Sem valor padrao, de proposito: uma chave "padrao" e' uma chave publica.
SECRET_KEY = os.environ["SECRET_KEY"]
ALGORITMO = "HS256"
TOKEN_DURA_MINUTOS = 60
# Diz ao FastAPI onde fica o login. E' isto que faz o botao Authorize
# aparecer no /docs -- e, sem token no cabecalho, e' ele que responde 401.
esquema_oauth = OAuth2PasswordBearer(tokenUrl="/usuarios/login")
def gerar_hash(senha: str) -> str:
    """A senha entra, uma impressao digital dela sai. Nao ha' caminho de volta."""
    return bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()
def conferir_senha(senha: str, senha_hash: str) -> bool:
    """Refaz a impressao digital e compara. A senha guardada nunca aparece.ddddd"""
    return bcrypt.checkpw(senha.encode(), senha_hash.encode())