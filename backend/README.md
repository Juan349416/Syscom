# SisCom — Sistema Comercial (backend FastAPI)

Estudo de caso do IFG Câmpus Jataí (Programação II), agora reorganizado com
**padrões de projeto**. A lista completa, com o antes/depois de cada um, está em
[`docs/padroes-de-projeto.md`](docs/padroes-de-projeto.md).

## Como Rodar

```bash
poetry install
poetry run uvicorn app.main:app --reload
```

Abra **http://127.0.0.1:8000/docs**. Login inicial (criado sozinho na primeira
execução): `admin` / `admin123`. Clique em **Authorize** para usar as rotas
protegidas.

Testes:

```bash
poetry run python testes/test_padroes.py   # regras de negócio, sem banco
poetry run python testes/test_fluxo.py     # fluxo completo da API
```

## Estrutura

```
app/
├── config.py          # Singleton: configuração única da aplicação
├── database.py        # Singleton (engine) + Data Mapper (entidade <-> tabela)
├── unit_of_work.py    # Unit of Work: a transação como context manager
├── eventos.py         # Observer: publicador + assinantes (log, estoque baixo)
├── main.py            # Application Factory: monta e sobe a aplicação
└── comercial/
    ├── models.py        # Domain Model — classes puras, sem banco e sem HTTP
    ├── erros.py         # as recusas do domínio (sem código HTTP dentro)
    ├── estrategias.py   # Strategy — parcelamento e hash de senha
    ├── builders.py      # Builder — monta Financeiro + parcelas
    ├── validacoes.py    # Chain of Responsibility — as regras da venda
    ├── repository.py    # Repository + Template Method
    ├── fabricas.py      # Abstract Factory / Factory Method
    ├── service.py       # Service Layer / Facade + Template Method
    ├── schemas.py       # DTO (Pydantic) — contrato da API
    ├── dependencias.py  # injeção de dependências (Depends)
    └── controller.py    # as rotas
```

Fluxo de uma requisição:

```
HTTP → controller → Service (Facade)
                      ├── Chain of Responsibility  (valida)
                      ├── Builder + Strategy       (monta o financeiro)
                      ├── Fábrica → Repository     (lê/grava)
                      ├── Unit of Work             (commit ou rollback)
                      └── Observer                 (anuncia o que aconteceu)
```

## Mapeamento dos requisitos

| Requisito | Onde está |
|---|---|
| RF001–RF004 (cadastros) | `controller._crud_router` + `CadastroService` (Template Method) |
| RF005 (produto exige categoria) | `ProdutoCadastroService.validar_antes_de_criar` |
| RF006/RF007 (venda/compra com vários produtos) | `Venda.itens` / `Compra.itens` + `relationship` em `database.py` |
| RF008 (produto × fornecedor N:N) | `produto_fornecedor_table` + `relationship` em `database.py` |
| RF009/RF010 (gerar conta a pagar/receber) | `FinanceiroBuilder` chamado por `CompraService`/`VendaService` |
| RF011 (dar baixa) | `FinanceiroService.dar_baixa_em_parcela` → `POST /financeiro/parcelas/{id}/baixa` |
| RF012/RF013 (relatórios com filtro) | `RelatorioService` → `GET /relatorios/vendas`, `/relatorios/compras` |
| RF014 (relatório de contas) | `FinanceiroService.relatorio_contas` → `GET /financeiro/contas` |
| RF015 / RNF-S001 (usuário e acesso) | `AuthService` + `Depends(get_usuario_logado)` / `exigir_admin` |
| RF016 (só uma camada toca o banco) | apenas `repository.py` e `database.py` usam SQLAlchemy |
| RNF-P001–P007 (estoque, CPF, valores) | regras dentro de `Produto`; orquestração nos Services; corrente em `validacoes.py` |
| RNF-P009–P011 (parcelas por forma de pagamento) | `estrategias.py` + `builders.py` |
| RNF-S002 (log por operação) | middleware em `main.py` + `AssinanteDeLog` (Observer) → `siscom.log` |
| RNF-T004 (camadas) | a árvore acima |

## Diferenças em relação à versão Java

SQLAlchemy 2.0 no lugar do Hibernate, Poetry no lugar do Maven, `logging` no lugar
do Log4j2. O RNF-P008 (JasperReports) sai como JSON estruturado pela API — gerar o
PDF fica com quem consome, ou com uma lib como `reportlab` mais adiante.

O token de autenticação é simples, guardado em memória (`GerenciadorDeTokens`).
Trocar por JWT assinado não muda a interface do `AuthService` — é exatamente por
isso que ele está isolado atrás de uma classe.
