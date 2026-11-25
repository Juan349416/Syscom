# -*- coding: utf-8 -*-
"""
app/nucleo/erros.py

As recusas. Fica em `nucleo` (e nao dentro de um dominio especifico)
porque e usado por VARIOS dominios ao mesmo tempo: um produto
inexistente pode ser recusado tanto por compras/service.py quanto por
vendas/service.py quanto por produtos/controller.py. Toda vez que uma
regra de negocio impede uma operacao, o codigo levanta uma dessas
excecoes em vez de travar com um erro tecnico - e cada controller.py
traduz para o codigo HTTP certo (hoje, um unico lugar: app/main.py).
"""


class SisComError(Exception):
    """Classe base de todas as recusas do SisCom."""


class NaoEncontradoError(SisComError):
    """Uma entidade referenciada (produto, cliente, forma de pagamento...) nao existe."""


class EstoqueInsuficienteError(SisComError):
    """RNF-P003: venda de produto com estoque menor que a quantidade pedida (ou < 1)."""


class LimiteVendasCpfError(SisComError):
    """RNF-P004: o CPF ja atingiu o limite de vendas no mes."""


class CredenciaisInvalidasError(SisComError):
    """RF015 / RNF-S001: login ou senha incorretos, ou token invalido/expirado."""


class LoginJaCadastradoError(SisComError):
    """RF015: ja existe um usuario com este login."""


class RegraDeNegocioError(SisComError):
    """Qualquer outra recusa de regra (ex.: parcela ja baixada, valor invalido)."""

