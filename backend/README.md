# SisCom — Sistema Comercial (backend FastAPI)

Estudo de caso do IFG Câmpus Jataí (Programação II), organizado em **padrões de
projeto**:

| Categoria | Padrões |
|---|---|
| **Criacionais** | Factory Method |
| **Estruturais** | Composite, Facade, Adapter, Decorator |
| **Comportamentais** | Chain of Responsibility, Strategy, Observer |
| **De arquitetura** | Service Layer, Repository, Injeção de Dependência, Unit of Work |

Onde cada um está, que problema resolve e como demonstrar:
[`docs/padroes-de-projeto.md`](docs/padroes-de-projeto.md).

## Como rodar

```bash
poetry install
poetry run uvicorn app.main:app --reload
```

Abra **http://127.0.0.1:8000/docs**. Login inicial (criado sozinho na primeira
execução): `admin` / `admin123`. Clique em **Authorize** para usar as rotas
protegidas. A URL do banco vem de `DATABASE_URL` (veja `.env.example`).

## Testes

```bash
python testes/test_padroes.py         # 1+ teste por padrão, SEM banco e SEM servidor
python testes/test_fluxo.py           # fluxo completo da API (SQLite temporário)
python testes/test_usuarios_admin.py  # RF015: só ADMIN cadastra usuário
# ou tudo de uma vez, se tiver o pytest:  python -m pytest -q testes
```

## Estrutura

```
app/
├── main.py  config.py  database.py  nucleo/erros.py
├── criacionais/       factory_method/
├── estruturais/       composite/  facade/  adapter/  decorator/
├── comportamentais/   chain_of_responsibility/  strategy/  observer/
├── arquitetura/       service_layer/  repository/  unit_of_work/  injecao_dependencia/
└── dominios/          auth  categorias  clientes  fornecedores  produtos
                       formas_pagamento  tipos_conta  compras  vendas
                       financeiro  relatorios
```

Cada domínio tem `models.py`, `schemas.py`, `repository.py`, `service.py` e
`controller.py`. Detalhes em [`docs/regras-de-negocio.md`](docs/regras-de-negocio.md).

## Endpoints novos nesta versão

Todas as rotas anteriores continuam iguais (o app Flutter não muda). Entraram:

- `GET /relatorios/consolidado` — árvore de relatórios (Composite): vendas − compras
  e contas a receber − a pagar pendentes.
- `GET /relatorios/exportar?relatorio=vendas|compras|consolidado&formato=csv|json` —
  exportação (Adapter).

Também passou a valer a regra de que **uma parcela já baixada não pode ser baixada
de novo** (409), que o teste de fluxo já esperava.

## Mapeamento dos requisitos

| Requisito | Onde está |
|---|---|
| RF001–RF004 (cadastros) | `CadastroService` (Template Method) + `dominios/<x>/service.py` |
| RF005 (produto exige categoria) | `ProdutoService.validar_antes_de_criar` |
| RF006/RF007 (venda/compra com vários itens) | `Venda.itens` / `Compra.itens` + `relationship` em `database.py` |
| RF008 (produto × fornecedor N:N) | `produto_fornecedor_table` em `database.py` |
| RF009/RF010 (conta a pagar/receber) | Factory Method `CriadorDeContaAPagar` / `CriadorDeContaAReceber` |
| RF011 (dar baixa) | `FinanceiroService.dar_baixa_em_parcela` → `POST /financeiro/parcelas/{id}/baixa` |
| RF012/RF013 (relatórios com filtro) | `RelatorioService` → `GET /relatorios/vendas`, `/relatorios/compras` |
| RF014 (relatório de contas) | `FinanceiroService.relatorio_contas` → `GET /financeiro/contas` |
| RF015 / RNF-S001 (usuário e acesso) | `AuthService` + `Depends(get_usuario_logado)` |
| RF016 (só uma camada toca o banco) | `repository.py`, `arquitetura/repository`, Unit of Work e `database.py` |
| RNF-P001–P007 (estoque, CPF, valores) | regras na entidade `Produto` + corrente de validação |
| RNF-P009–P011 (parcelas por forma de pagamento) | Strategy de parcelamento |
| RNF-S002 (log por operação) | middleware + Decorator `RepositorioComLog` + Observer `AssinanteDeLog` → `siscom.log` |
| RNF-T004 (camadas) | árvore acima |

## Diferenças em relação à versão Java

SQLAlchemy 2.0 no lugar do Hibernate, Poetry no lugar do Maven, `logging` no lugar
do Log4j2. O RNF-P008 (JasperReports) sai como JSON/CSV pela API; PDF é questão de
mais um adaptador. O token de autenticação é simples, em memória (`GerenciadorDeTokens`);
trocar por JWT não muda a interface do `AuthService`.
