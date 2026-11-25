"""PADRAO DE ARQUITETURA: Injecao de Dependencia (o "container" do FastAPI).

Nenhuma classe do sistema cria as proprias dependencias: elas CHEGAM pelo
construtor. Quem monta a arvore e' este arquivo, atraves do `Depends`:

    get_sessao  ->  get_uow  ->  get_fabrica  ->  get_fachada  ->  controller
    (Session)      (UnitOfWork)  (Factory)       (Facade)

O FastAPI resolve a arvore inteira a cada requisicao e guarda o resultado de
cada dependencia DENTRO da mesma requisicao: todos os services de uma chamada
dividem a MESMA sessao e, portanto, a MESMA transacao.

Por que isso importa: em teste, `app.dependency_overrides[get_fabrica] = ...`
troca um elo da arvore (um banco falso, uma fabrica em memoria) sem mexer em
nenhuma linha de controller ou service - veja testes/test_padroes.py.
"""
from __future__ import annotations

from typing import Callable, Iterator, Type, TypeVar

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.arquitetura.service_layer.service_base import ServiceBase
from app.arquitetura.unit_of_work.unidade_de_trabalho import UnidadeDeTrabalho
from app.comportamentais.observer.eventos import PublicadorDeEventos
from app.comportamentais.strategy.senha import EstrategiaDeSenha, HashSha256
from app.criacionais.factory_method.fabrica_de_repositorios import FabricaDeRepositorios, FabricaSQLAlchemy
from app.dominios.auth.models import Usuario
from app.dominios.auth.service import AuthService
from app.estruturais.facade.comercial_facade import ComercialFacade

S = TypeVar("S", bound=ServiceBase)

esquema_oauth = OAuth2PasswordBearer(tokenUrl="auth/login")


def _sessao_local() -> Session:
    # import tardio: app.database mapeia entidades e le a URL do banco.
    from app.database import SessionLocal
    return SessionLocal()


# --- a arvore de dependencias --------------------------------------------
def get_sessao() -> Iterator[Session]:
    """Uma sessao por requisicao, fechada no fim mesmo se der erro."""
    sessao = _sessao_local()
    try:
        yield sessao
    finally:
        sessao.close()


def get_uow(sessao: Session = Depends(get_sessao)) -> UnidadeDeTrabalho:
    return UnidadeDeTrabalho(sessao)


def get_fabrica(uow: UnidadeDeTrabalho = Depends(get_uow)) -> FabricaDeRepositorios:
    # registrar_chamadas=True: cada repositorio sai embrulhado no Decorator de log (RNF-S002)
    return FabricaSQLAlchemy(uow.sessao, registrar_chamadas=True)


def get_publicador() -> PublicadorDeEventos:
    return PublicadorDeEventos()


def get_estrategia_de_senha() -> EstrategiaDeSenha:
    """Para usar bcrypt: devolva HashBcrypt() aqui. Nada mais muda."""
    return HashSha256()


def get_fachada(uow: UnidadeDeTrabalho = Depends(get_uow),
                fabrica: FabricaDeRepositorios = Depends(get_fabrica),
                publicador: PublicadorDeEventos = Depends(get_publicador),
                senhas: EstrategiaDeSenha = Depends(get_estrategia_de_senha)) -> ComercialFacade:
    """FACADE: a unica porta de entrada do modulo comercial para os controllers."""
    return ComercialFacade(uow, fabrica, publicador, senhas)


def fornecer_servico(classe_service: Type[S]) -> Callable[..., S]:
    """FACTORY METHOD de dependencia: devolve a funcao `Depends` do service pedido.
    Substitui as dezenas de `get_*_service` que existiam, uma por controller."""

    def dependencia(uow: UnidadeDeTrabalho = Depends(get_uow),
                    fabrica: FabricaDeRepositorios = Depends(get_fabrica),
                    publicador: PublicadorDeEventos = Depends(get_publicador)) -> S:
        return classe_service(uow, fabrica, publicador)

    return dependencia


def montar_fachada(sessao: Session) -> ComercialFacade:
    """O mesmo encadeamento, feito na mao, para quem esta' FORA de uma requisicao
    (ex.: o startup, que cria o admin inicial)."""
    uow = UnidadeDeTrabalho(sessao)
    return ComercialFacade(uow, FabricaSQLAlchemy(sessao, registrar_chamadas=True),
                           PublicadorDeEventos(), HashSha256())


# --- RNF-S001: o porteiro --------------------------------------------------
def get_usuario_logado(token: str = Depends(esquema_oauth)) -> Usuario:
    """Qualquer rota que declarar `Depends(get_usuario_logado)` fica protegida:
    sem cracha valido, 401 antes de a rota rodar."""
    usuario = AuthService.usuario_do_token(token)
    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalido ou expirado.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return usuario


def get_admin_logado(usuario: Usuario = Depends(get_usuario_logado)) -> Usuario:
    """Igual a get_usuario_logado, mas so' deixa passar o perfil ADMIN (403 para os demais).
    A checagem fica no servidor de proposito: esconder o botao no app nao protege a rota."""
    if usuario.perfil != "ADMIN":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Apenas administradores podem gerenciar usuarios.")
    return usuario
