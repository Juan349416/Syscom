# -*- coding: utf-8 -*-
"""
app/vendas/controller.py

A rota de registrar uma venda. Compoe repositorios de quatro dominios
diferentes (produtos, clientes, formas_pagamento, financeiro) via
Depends, todos compartilhando a mesma Session/transacao.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.controller import get_usuario_logado
from app.auth.models import Usuario
from app.database import get_db
from app.nucleo.erros import EstoqueInsuficienteError, LimiteVendasCpfError, NaoEncontradoError
from app.vendas import schemas
from app.vendas.models import ItemVenda
from app.vendas.repository import VendaRepositorio
from app.vendas.service import VendaService
from app.clientes.controller import get_cliente_repositorio
from app.clientes.repository import ClienteRepositorio
from app.financeiro.controller import get_financeiro_repositorio
from app.financeiro.repository import FinanceiroRepositorio
from app.formas_pagamento.controller import get_forma_pagamento_repositorio
from app.formas_pagamento.repository import FormaPagamentoRepositorio
from app.produtos.controller import get_produto_repositorio
from app.produtos.repository import ProdutoRepositorio


def get_venda_repositorio(db: Session = Depends(get_db)) -> VendaRepositorio:
    return VendaRepositorio(db)


def get_venda_service(
    db: Session = Depends(get_db),
    vendas: VendaRepositorio = Depends(get_venda_repositorio),
    produtos: ProdutoRepositorio = Depends(get_produto_repositorio),
    clientes: ClienteRepositorio = Depends(get_cliente_repositorio),
    formas_pagamento: FormaPagamentoRepositorio = Depends(get_forma_pagamento_repositorio),
    financeiros: FinanceiroRepositorio = Depends(get_financeiro_repositorio),
) -> VendaService:
    return VendaService(db, vendas, produtos, clientes, formas_pagamento, financeiros)


router = APIRouter(prefix="/vendas", tags=["Vendas"])


@router.post("", response_model=schemas.VendaSaida, status_code=status.HTTP_201_CREATED)
def registrar_venda(entrada: schemas.VendaEntrada, servico: VendaService = Depends(get_venda_service),
                     _usuario: Usuario = Depends(get_usuario_logado)):
    itens = [ItemVenda(**item.model_dump()) for item in entrada.itens]
    try:
        return servico.registrar_venda(entrada.cliente_id, itens, entrada.forma_pagamento_id,
                                        entrada.data_venda)
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro))
    except (EstoqueInsuficienteError, LimiteVendasCpfError) as erro:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(erro))
