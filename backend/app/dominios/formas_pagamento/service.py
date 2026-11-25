# -*- coding: utf-8 -*-
"""app/dominios/formas_pagamento/service.py - o cadastro de FormaPagamento (RF001-RF004).

Service Layer sobre o Template Method de `CadastroService`: o roteiro
(criar, buscar, listar, excluir) e a transacao (Unit of Work) ja vem pronto;
aqui so' se declara qual repositorio usar."""

from __future__ import annotations

from app.arquitetura.service_layer.cadastro_service import CadastroService
from app.dominios.formas_pagamento.models import FormaPagamento
from app.dominios.formas_pagamento.repository import FormaPagamentoRepositorio


class FormaPagamentoService(CadastroService[FormaPagamento]):
    tipo_repositorio = FormaPagamentoRepositorio
    rotulo = "Forma de pagamento"
