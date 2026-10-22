# -*- coding: utf-8 -*-
"""
app/main.py

Ponto de entrada. Roda com:

    uvicorn app.main:app --reload

Depois acesse http://127.0.0.1:8000/docs para a documentacao interativa
(Swagger UI). Cada dominio (pasta) tem seu proprio `router` em
controller.py - aqui so juntamos todos num unico FastAPI().
"""

import logging
import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.database import iniciar_banco, SessionLocal
from app.auth.controller import router as router_auth
from app.auth.repository import UsuarioRepositorio
from app.auth.service import AuthService
from app.categorias.controller import router as router_categorias
from app.clientes.controller import router as router_clientes
from app.compras.controller import router as router_compras
from app.financeiro.controller import router as router_financeiro
from app.formas_pagamento.controller import router as router_formas_pagamento
from app.fornecedores.controller import router as router_fornecedores
from app.produtos.controller import router as router_produtos
from app.relatorios.controller import router as router_relatorios
from app.tipos_conta.controller import router as router_tipos_conta
from app.vendas.controller import router as router_vendas

# RNF-S002: log de cada requisicao (equivalente a "cada metodo executado" numa API web)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("siscom.log", encoding="utf-8"), logging.StreamHandler()],
)
log = logging.getLogger("siscom")


def criar_app() -> FastAPI:
    iniciar_banco()  # mapeia as entidades e cria as tabelas (app/database.py)

    app = FastAPI(
        title="SisCom - Sistema Comercial",
        description=(
            "API do estudo de caso SisCom (IFG Jataí, Programação II), "
            "organizada por dominio de negocio: cada pasta em app/ "
            "(auth, categorias, fornecedores, clientes, produtos, "
            "formas_pagamento, tipos_conta, compras, vendas, financeiro, "
            "relatorios) tem seu proprio models/schemas/repository/service/controller."
        ),
        version="1.0.0",
    )

    # CORS: o Flutter Web roda no navegador (origem http://localhost:<porta
    # aleatoria>) e chama a API em outra origem (:8000). Sem isto o navegador
    # bloqueia o preflight OPTIONS e o app mostra "Failed to fetch".
    # Em desenvolvimento liberamos qualquer porta de localhost/127.0.0.1.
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

    # A ordem de inclusao nao importa para o roteamento, mas segue o
    # fluxo natural do sistema: primeiro quem autentica, depois os
    # cadastros simples, depois os casos de uso que os combinam.
    for router in (
        router_auth,
        router_categorias, router_fornecedores, router_clientes, router_produtos,
        router_formas_pagamento, router_tipos_conta,
        router_compras, router_vendas, router_financeiro, router_relatorios,
    ):
        app.include_router(router)

    @app.on_event("startup")
    def criar_usuario_admin_padrao():
        # RF015: garante que exista pelo menos um usuario para logar
        db = SessionLocal()
        try:
            AuthService(db, UsuarioRepositorio(db)).garantir_admin_inicial()
        finally:
            db.close()

    @app.get("/", tags=["Status"])
    def raiz():
        return {"sistema": "SisCom", "status": "no ar", "docs": "/docs"}

    return app


app = criar_app()
