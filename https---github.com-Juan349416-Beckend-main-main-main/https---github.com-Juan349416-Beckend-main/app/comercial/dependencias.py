"""A montagem das dependencias (o "container" do FastAPI).

Esta cadeia -- sessao -> Unit of Work -> Fabrica -> Service -- e' o que o
Spring faria com @Autowired no Java. O `Depends` resolve a arvore inteira a
cada requisicao, e como ele guarda o resultado de cada dependencia dentro
da mesma requisicao, TODOS os services de uma chamada compartilham a MESMA
sessao e, portanto, a MESMA transacao.

Compare com o controller antigo: eram 11 funcoes `get_*_repositorio` mais
9 `get_*_service`. Com a Fabrica e o Template Method, sobraram estas.
"""
from __future__ import annotations

from typing import Type

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.comercial import repository as repo
from app.comercial.fabricas import FabricaDeRepositorios, FabricaSQLAlchemy
from app.comercial.models import Usuario
from app.comercial.service import (
    AuthService, CadastroService, CompraService, FinanceiroService, ProdutoCadastroService,
    RelatorioService, VendaService,
)
from app.database import Database
from app.unit_of_work import UnidadeDeTrabalho

esquema_oauth = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_sessao() -> Session:
    """Uma sessao por requisicao, fechada no fim mesmo se der erro."""
    sessao = Database().nova_sessao()
    try:
        yield sessao
    finally:
        sessao.close()


def get_uow(sessao: Session = Depends(get_sessao)) -> UnidadeDeTrabalho:
    return UnidadeDeTrabalho(sessao)


def get_fabrica(uow: UnidadeDeTrabalho = Depends(get_uow)) -> FabricaDeRepositorios:
    return FabricaSQLAlchemy(uow.sessao)


def get_compra_service(uow=Depends(get_uow), fabrica=Depends(get_fabrica)) -> CompraService:
    return CompraService(uow, fabrica)


def get_venda_service(uow=Depends(get_uow), fabrica=Depends(get_fabrica)) -> VendaService:
    return VendaService(uow, fabrica)


def get_financeiro_service(uow=Depends(get_uow), fabrica=Depends(get_fabrica)) -> FinanceiroService:
    return FinanceiroService(uow, fabrica)


def get_relatorio_service(uow=Depends(get_uow), fabrica=Depends(get_fabrica)) -> RelatorioService:
    return RelatorioService(uow, fabrica)


def get_auth_service(uow=Depends(get_uow), fabrica=Depends(get_fabrica)) -> AuthService:
    return AuthService(uow, fabrica)


def fabricar_cadastro_service(tipo_repositorio: Type[repo.RepositorioBase],
                              classe_service: Type[CadastroService] = CadastroService):
    """FACTORY METHOD de dependencia: devolve a funcao `Depends` do cadastro
    pedido. E' isto que substitui as seis funcoes `get_*_service` repetidas.
    """
    if classe_service is ProdutoCadastroService:
        def dependencia(uow=Depends(get_uow), fabrica=Depends(get_fabrica)) -> CadastroService:
            return ProdutoCadastroService(uow, fabrica)
    else:
        def dependencia(uow=Depends(get_uow), fabrica=Depends(get_fabrica)) -> CadastroService:
            return classe_service(uow, fabrica, tipo_repositorio)

    return dependencia


# --- RNF-S001: o porteiro ---------------------------------------------------
def get_usuario_logado(token: str = Depends(esquema_oauth)) -> Usuario:
    """Qualquer rota que declarar `Depends(get_usuario_logado)` fica
    protegida: sem cracha valido, 401 antes de a rota rodar."""
    usuario = AuthService.usuario_do_token(token)
    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalido ou expirado.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return usuario


def exigir_admin(usuario: Usuario = Depends(get_usuario_logado)) -> Usuario:
    """RF015: so' admin cadastra usuario."""
    if not usuario.e_admin():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Apenas o perfil ADMIN pode fazer isso.")
    return usuario
