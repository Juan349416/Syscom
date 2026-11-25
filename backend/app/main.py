# -*- coding: utf-8 -*-
"""
app/main.py

Ponto de entrada. Roda com:

    uvicorn app.main:app --reload

Depois acesse http://127.0.0.1:8000/docs (Swagger UI).

Aqui so' se COMPOE a aplicacao: junta os routers de cada dominio, inscreve
os observadores de eventos e traduz as recusas de negocio em codigos HTTP.
"""

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.arquitetura.injecao_dependencia.providers import montar_fachada
from app.comportamentais.observer.assinantes import registrar_assinantes_padrao
from app.database import SessionLocal, iniciar_banco
from app.dominios.auth.controller import router as router_auth
from app.dominios.categorias.controller import router as router_categorias
from app.dominios.clientes.controller import router as router_clientes
from app.dominios.compras.controller import router as router_compras
from app.dominios.financeiro.controller import router as router_financeiro
from app.dominios.formas_pagamento.controller import router as router_formas_pagamento
from app.dominios.fornecedores.controller import router as router_fornecedores
from app.dominios.produtos.controller import router as router_produtos
from app.dominios.relatorios.controller import router as router_relatorios
from app.dominios.tipos_conta.controller import router as router_tipos_conta
from app.dominios.vendas.controller import router as router_vendas
from app.nucleo.erros import (
    CredenciaisInvalidasError, EstoqueInsuficienteError, LimiteVendasCpfError,
    LoginJaCadastradoError, NaoEncontradoError, RegraDeNegocioError, SisComError,
)

# RNF-S002: log de cada requisicao e (via Decorator) de cada chamada a repositorio
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("siscom.log", encoding="utf-8"), logging.StreamHandler()],
)
log = logging.getLogger("siscom")

# Quem traduz recusa de negocio em HTTP e' este mapa - os controllers nao tem
# try/except, e os services nao sabem que HTTP existe.
STATUS_POR_ERRO = {
    NaoEncontradoError: 404,
    EstoqueInsuficienteError: 409,
    LimiteVendasCpfError: 409,
    LoginJaCadastradoError: 409,
    RegraDeNegocioError: 409,
    CredenciaisInvalidasError: 401,
}


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    # RF015: garante que exista pelo menos um usuario para logar
    sessao = SessionLocal()
    try:
        montar_fachada(sessao).garantir_admin_inicial()
    finally:
        sessao.close()
    yield


def criar_app() -> FastAPI:
    iniciar_banco()                # mapeia as entidades e cria as tabelas (app/database.py)
    registrar_assinantes_padrao()  # OBSERVER: inscreve log e alerta de estoque

    app = FastAPI(
        title="SisCom - Sistema Comercial",
        description=(
            "API do estudo de caso SisCom (IFG Jatai, Programacao II). "
            "Organizada por padroes de projeto: criacionais, estruturais, "
            "comportamentais e de arquitetura (veja docs/padroes-de-projeto.md)."
        ),
        version="2.0.0",
        lifespan=ciclo_de_vida,
    )

    # CORS: o Flutter Web roda no navegador (origem http://localhost:<porta
    # aleatoria>) e chama a API em outra origem (:8000). Sem isto o navegador
    # bloqueia o preflight OPTIONS e o app mostra "Failed to fetch".
    app.add_middleware(
        CORSMiddleware,
        allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def logar_requisicoes(request: Request, call_next):
        inicio = time.time()
        resposta = await call_next(request)
        duracao_ms = (time.time() - inicio) * 1000
        log.info(f"{request.method} {request.url.path} -> {resposta.status_code} ({duracao_ms:.1f}ms)")
        return resposta

    @app.exception_handler(SisComError)
    async def traduzir_erro_de_negocio(request: Request, erro: SisComError):
        codigo = next((c for tipo, c in STATUS_POR_ERRO.items() if isinstance(erro, tipo)), 400)
        return JSONResponse(status_code=codigo, content={"detail": str(erro)})

    for router in (
        router_auth,
        router_categorias, router_fornecedores, router_clientes, router_produtos,
        router_formas_pagamento, router_tipos_conta,
        router_compras, router_vendas, router_financeiro, router_relatorios,
    ):
        app.include_router(router)

    @app.get("/", tags=["Status"])
    def raiz():
        return {"sistema": "SisCom", "status": "no ar", "docs": "/docs"}

    return app


app = criar_app()
