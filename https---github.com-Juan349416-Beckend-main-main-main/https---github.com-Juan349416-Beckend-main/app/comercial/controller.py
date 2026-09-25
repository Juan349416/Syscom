"""As rotas (a camada de apresentacao da API).

O controller NAO tem regra de negocio: ele traduz HTTP <-> Service. Repare
que ele nao importa repositorio, builder, estrategia nem corrente de
validacao -- fala so' com a Facade (os Services).

`_crud_router` e' um FACTORY METHOD de rotas: monta os quatro endpoints dos
cadastros simples uma vez e reusa seis vezes (RF001-RF004).
"""
from datetime import date
from typing import List, Optional, Type

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel

from app.comercial import repository as repo
from app.comercial import schemas
from app.comercial.dependencias import (
    exigir_admin, fabricar_cadastro_service, get_auth_service, get_compra_service,
    get_financeiro_service, get_relatorio_service, get_usuario_logado, get_venda_service,
)
from app.comercial.erros import (
    CredenciaisInvalidasError, EstoqueInsuficienteError, LimiteVendasCpfError,
    NaoEncontradoError, RegraDeNegocioError,
)
from app.comercial.models import (
    Categoria, Cliente, FormaPagamento, Fornecedor, ItemCompra, ItemVenda, Produto, TipoConta, Usuario,
)
from app.comercial.service import (
    AuthService, CadastroService, CompraService, FinanceiroService, ProdutoCadastroService,
    RelatorioService, VendaService,
)

router = APIRouter()


# ---------------------------------------------------------------------------
# Autenticacao (RF015 / RNF-S001)
# ---------------------------------------------------------------------------
router_auth = APIRouter(prefix="/auth", tags=["Autenticacao"])


@router_auth.post("/login", response_model=schemas.TokenSaida)
def login(form: OAuth2PasswordRequestForm = Depends(),
          servico: AuthService = Depends(get_auth_service)):
    try:
        return schemas.TokenSaida(access_token=servico.login(form.username, form.password))
    except CredenciaisInvalidasError as erro:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(erro),
                            headers={"WWW-Authenticate": "Bearer"})


@router_auth.post("/usuarios", response_model=schemas.UsuarioSaida,
                  status_code=status.HTTP_201_CREATED)
def cadastrar_usuario(entrada: schemas.UsuarioEntrada,
                      servico: AuthService = Depends(get_auth_service),
                      _admin: Usuario = Depends(exigir_admin)):
    try:
        return servico.cadastrar_usuario(entrada.nome, entrada.login, entrada.senha, entrada.perfil)
    except RegraDeNegocioError as erro:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(erro))


@router_auth.get("/eu", response_model=schemas.UsuarioSaida)
def quem_sou_eu(usuario: Usuario = Depends(get_usuario_logado)):
    return usuario


# ---------------------------------------------------------------------------
# Cadastros simples (RF001-RF005)
# ---------------------------------------------------------------------------
def _crud_router(prefix: str, tag: str, entrada_schema: Type[BaseModel],
                 saida_schema: Type[BaseModel], classe_entidade: type,
                 tipo_repositorio, classe_service=CadastroService) -> APIRouter:
    r = APIRouter(prefix=prefix, tags=[tag])
    get_service = fabricar_cadastro_service(tipo_repositorio, classe_service)

    @r.post("", response_model=saida_schema, status_code=status.HTTP_201_CREATED)
    def criar(entrada: entrada_schema, servico: CadastroService = Depends(get_service),
              _usuario: Usuario = Depends(get_usuario_logado)):
        try:
            return servico.criar(classe_entidade(**entrada.model_dump()))
        except NaoEncontradoError as erro:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro))
        except RegraDeNegocioError as erro:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(erro))

    @r.get("", response_model=List[saida_schema])
    def listar(servico: CadastroService = Depends(get_service),
               _usuario: Usuario = Depends(get_usuario_logado)):
        return servico.listar()

    @r.get("/{id_}", response_model=saida_schema)
    def buscar(id_: int, servico: CadastroService = Depends(get_service),
               _usuario: Usuario = Depends(get_usuario_logado)):
        try:
            return servico.buscar(id_)
        except NaoEncontradoError as erro:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro))

    @r.delete("/{id_}", status_code=status.HTTP_204_NO_CONTENT)
    def excluir(id_: int, servico: CadastroService = Depends(get_service),
                _usuario: Usuario = Depends(get_usuario_logado)):
        servico.excluir(id_)

    return r


router_categorias = _crud_router("/categorias", "Categorias", schemas.CategoriaEntrada,
                                 schemas.CategoriaSaida, Categoria, repo.CategoriaRepositorio)
router_fornecedores = _crud_router("/fornecedores", "Fornecedores", schemas.FornecedorEntrada,
                                   schemas.FornecedorSaida, Fornecedor, repo.FornecedorRepositorio)
router_clientes = _crud_router("/clientes", "Clientes", schemas.ClienteEntrada,
                               schemas.ClienteSaida, Cliente, repo.ClienteRepositorio)
router_produtos = _crud_router("/produtos", "Produtos", schemas.ProdutoEntrada,
                               schemas.ProdutoSaida, Produto, repo.ProdutoRepositorio,
                               ProdutoCadastroService)  # RF005: tem regra propria
router_formas_pagamento = _crud_router("/formas-pagamento", "Formas de pagamento",
                                       schemas.FormaPagamentoEntrada, schemas.FormaPagamentoSaida,
                                       FormaPagamento, repo.FormaPagamentoRepositorio)
router_tipos_conta = _crud_router("/tipos-conta", "Tipos de conta", schemas.TipoContaEntrada,
                                  schemas.TipoContaSaida, TipoConta, repo.TipoContaRepositorio)


# ---------------------------------------------------------------------------
# Compras (RF007 / RF009)
# ---------------------------------------------------------------------------
router_compras = APIRouter(prefix="/compras", tags=["Compras"])


@router_compras.post("", response_model=schemas.CompraSaida, status_code=status.HTTP_201_CREATED)
def registrar_compra(entrada: schemas.CompraEntrada,
                     servico: CompraService = Depends(get_compra_service),
                     _usuario: Usuario = Depends(get_usuario_logado)):
    itens = [ItemCompra(**item.model_dump()) for item in entrada.itens]
    try:
        return servico.registrar_compra(entrada.fornecedor_id, itens,
                                        entrada.forma_pagamento_id, entrada.data_compra)
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro))
    except RegraDeNegocioError as erro:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(erro))


# ---------------------------------------------------------------------------
# Vendas (RF006 / RF010 / RNF-P003 / RNF-P004)
# ---------------------------------------------------------------------------
router_vendas = APIRouter(prefix="/vendas", tags=["Vendas"])


@router_vendas.post("", response_model=schemas.VendaSaida, status_code=status.HTTP_201_CREATED)
def registrar_venda(entrada: schemas.VendaEntrada,
                    servico: VendaService = Depends(get_venda_service),
                    _usuario: Usuario = Depends(get_usuario_logado)):
    itens = [ItemVenda(**item.model_dump()) for item in entrada.itens]
    try:
        return servico.registrar_venda(entrada.cliente_id, itens,
                                       entrada.forma_pagamento_id, entrada.data_venda)
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro))
    except (EstoqueInsuficienteError, LimiteVendasCpfError, RegraDeNegocioError) as erro:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(erro))


# ---------------------------------------------------------------------------
# Financeiro (RF011 / RF014)
# ---------------------------------------------------------------------------
router_financeiro = APIRouter(prefix="/financeiro", tags=["Financeiro"])


@router_financeiro.post("/parcelas/{id_parcela}/baixa", response_model=schemas.ParcelaSaida)
def dar_baixa(id_parcela: int, entrada: schemas.BaixaEntrada,
              servico: FinanceiroService = Depends(get_financeiro_service),
              _usuario: Usuario = Depends(get_usuario_logado)):
    try:
        return servico.dar_baixa_em_parcela(id_parcela, entrada.data_pagamento)
    except NaoEncontradoError as erro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(erro))
    except RegraDeNegocioError as erro:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(erro))


@router_financeiro.get("/contas", response_model=List[schemas.FinanceiroSaida])
def relatorio_contas(
    data_inicio: Optional[date] = Query(default=None),
    data_fim: Optional[date] = Query(default=None),
    pagar_ou_receber: Optional[int] = Query(default=None, ge=0, le=1,
                                            description="0=a pagar, 1=a receber"),
    servico: FinanceiroService = Depends(get_financeiro_service),
    _usuario: Usuario = Depends(get_usuario_logado),
):
    return servico.relatorio_contas(data_inicio, data_fim, pagar_ou_receber)


# ---------------------------------------------------------------------------
# Relatorios (RF012 / RF013)
# ---------------------------------------------------------------------------
router_relatorios = APIRouter(prefix="/relatorios", tags=["Relatorios"])


@router_relatorios.get("/vendas", response_model=List[schemas.VendaSaida])
def relatorio_vendas(
    data_inicio: Optional[date] = Query(default=None),
    data_fim: Optional[date] = Query(default=None),
    cliente_id: Optional[int] = Query(default=None),
    servico: RelatorioService = Depends(get_relatorio_service),
    _usuario: Usuario = Depends(get_usuario_logado),
):
    return servico.relatorio_vendas(data_inicio, data_fim, cliente_id)


@router_relatorios.get("/compras", response_model=List[schemas.CompraSaida])
def relatorio_compras(
    data_inicio: Optional[date] = Query(default=None),
    data_fim: Optional[date] = Query(default=None),
    fornecedor_id: Optional[int] = Query(default=None),
    servico: RelatorioService = Depends(get_relatorio_service),
    _usuario: Usuario = Depends(get_usuario_logado),
):
    return servico.relatorio_compras(data_inicio, data_fim, fornecedor_id)


for sub_router in (
    router_auth, router_categorias, router_fornecedores, router_clientes, router_produtos,
    router_formas_pagamento, router_tipos_conta, router_compras, router_vendas,
    router_financeiro, router_relatorios,
):
    router.include_router(sub_router)
