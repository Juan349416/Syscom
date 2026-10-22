"""As recusas do dominio.

Nenhuma delas conhece codigo HTTP: quem traduz `NaoEncontradoError` para
404 e' o controller (app/comercial/controller.py). Assim o mesmo Service
serviria para uma tela Swing, para um CLI ou para a API.
"""


class SisComError(Exception):
    """Classe base de todas as recusas do SisCom."""


class NaoEncontradoError(SisComError):
    """Uma entidade referenciada (produto, cliente, forma de pagamento...) nao existe."""


class EstoqueInsuficienteError(SisComError):
    """RNF-P003: estoque menor que a quantidade pedida (ou < 1)."""


class LimiteVendasCpfError(SisComError):
    """RNF-P004: o CPF ja atingiu o limite de vendas no mes."""


class CredenciaisInvalidasError(SisComError):
    """RF015 / RNF-S001: login ou senha incorretos, ou token invalido."""


class RegraDeNegocioError(SisComError):
    """Qualquer outra recusa de regra (ex.: categoria obrigatoria, RF005)."""
