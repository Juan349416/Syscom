# -*- coding: utf-8 -*-
"""
app/compras/controller.py

A rota de registrar uma compra. Compoe repositorios de quatro dominios
diferentes (produtos, fornecedores, formas_pagamento, financeiro) via
Depends - o FastAPI cacheia cada Depends dentro da mesma requisicao, ou
seja, todos compartilham a MESMA Session/transacao.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.controller import get_usuario_logado
from app.auth.models import Usuario
from app.database import get_db
from app.nucleo.erros import NaoEncontradoError
from app.compras import schemas
from app.compras.models import ItemCompra
from app.compras.repository import CompraRepositorio
from app.compras.service import CompraService
from app.financeiro.controller import get_financeiro_repositorio
from app.financeiro.repository import FinanceiroRepositorio
from app.fornecedores.controller import get_fornecedor_repositorio
from app.fornecedores.repository import FornecedorRepositorio
from app.formas_pagamento.controller import get_forma_pagamento_repositorio
from app.formas_pagamento.repository import FormaPagamentoRepositorio
from app.produtos.controller import get_produto_repositorio
from app.produtos.repository import ProdutoRepositorio


def get_compra_repositorio(db: Session = Depends(get_db)) -> CompraRepositorio:
    return CompraRepositorio(db)


def get_compra_service(
    db: Session = Depends(get_db),
    compras: CompraRepositorio = Depends(get_compra_repositorio),
    produtos: ProdutoRepositorio = Depends(get_produto_repositorio),
    fornecedores: FornecedorRepositorio = Depends(get_fornecedor_repositorio),
    formas_pagamento: FormaPagamentoRepositorio = Depends(get_forma_pagamento_repositorio),
    financeiros: FinanceiroRepositorio = Depends(get_financeiro_repositorio),
) -> CompraService:
    return CompraService(db, compras, produtos, fornecedores, formas_pagamento, financeiros)


router = APIRouter(prefix="/compras", tags=["Compras"])


@router.post("", response_model=schemas.CompraSaida, status_code=status.HTTP_201_CREATED)
def registrar_compra(entrada: schemas.CompraEntrada, servico: CompraService = Depends(get_compra_service),
                      _usuario: Usuario = Depends(get_usuario_logado)):
    itens = [ItemCompra(**item.model_dump()) for item in entrada.itens]
    try:
        return servico.registrar_compra(entrada.fornecedor_id, itens, entrada.forma_pagamento_id,
                                         entrada.data_compra)
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro))
