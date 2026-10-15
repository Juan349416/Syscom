# SisCom - Regras de negócio e arquitetura

Estudo de caso IFG Jataí (Programação II). Backend em FastAPI,
organizado **por domínio de negócio**: cada pasta em `app/` é um
domínio completo, com seu próprio `models.py`, `schemas.py`,
`repository.py`, `service.py` e `controller.py`.

```
app/
├── database.py             # infraestrutura compartilhada: engine, schema, Data Mapper
├── main.py                  # junta o router de cada domínio
├── nucleo/                    # infraestrutura compartilhada (não é um domínio)
│   ├── erros.py                 # hierarquia de exceções de negócio
│   └── repository_base.py        # CRUD genérico (Repository)
├── auth/                    # Usuario, login, get_usuario_logado
├── categorias/               # cadastro simples (RF001)
├── fornecedores/              # cadastro simples (RF002)
├── clientes/                   # cadastro simples (RF003)
├── produtos/                    # cadastro + regras de estoque/preço médio (RF004/RF005)
├── formas_pagamento/             # cadastro + regra de geração de parcelas
├── tipos_conta/                    # cadastro simples
├── compras/                         # RF007/RF009 — compõe produtos+fornecedores+formas_pagamento+financeiro
├── vendas/                           # RF006/RF010 — compõe produtos+clientes+formas_pagamento+financeiro
├── financeiro/                        # RF011/RF014 — contas a pagar/receber
└── relatorios/                          # RF012/RF013 — sem entidade própria
```

## Por que `database.py` e `nucleo/` ficam fora dos domínios

Um domínio é uma parte do negócio (produto, venda, financeiro...).
`database.py` (conexão única, schema, Data Mapper) e `nucleo/`
(hierarquia de exceções, CRUD genérico) não são regra de **nenhum**
domínio específico — são infraestrutura que todos os domínios usam.
Colocá-los dentro de um domínio qualquer criaria uma dependência
artificial; deixá-los soltos em `app/` os torna neutros.

- **`database.py`**: uma única `engine`/`SessionLocal` para o sistema
  inteiro (não faria sentido cada domínio abrir sua própria conexão).
  Importa a entidade de cada domínio (`app.produtos.models.Produto`,
  `app.vendas.models.Venda`...) só para **mapeá-la** (Data Mapper) à
  sua tabela — o domínio continua sem saber que um banco existe.
- **`nucleo/erros.py`**: as exceções de negócio (`NaoEncontradoError`,
  `EstoqueInsuficienteError`...) são levantadas por vários domínios ao
  mesmo tempo (um produto inexistente é recusado tanto por
  `compras/service.py` quanto por `vendas/service.py`).
- **`nucleo/repository_base.py`**: o `RepositorioBase` genérico
  (`adicionar`/`buscar_por_id`/`listar_todos`/`excluir`) é herdado por
  quase todo `repository.py` de domínio, para não reescrever o mesmo
  SQLAlchemy seis vezes.

## Como cada domínio se organiza por dentro

```
app/<dominio>/
├── models.py       # a(s) entidade(s) de domínio (dataclass pura) + suas regras próprias
├── schemas.py       # DTOs Pydantic de entrada/saída da API
├── repository.py      # as consultas (Repository) - estende RepositorioBase quando cabe
├── service.py           # o(s) caso(s) de uso (Service Layer)
└── controller.py          # as rotas + a injeção de dependências deste domínio
```

Cada `controller.py` monta sua própria cadeia
`get_db → Repositório(db) → Service(db, repositório)` e exporta as
funções `get_<dominio>_repositorio`/`get_<dominio>_service` — é assim
que um domínio usa outro. Por exemplo, `compras/controller.py` importa
`get_produto_repositorio` de `produtos/controller.py` para poder
validar e atualizar produtos dentro da mesma transação de uma compra.

## Dependências entre domínios (quem usa quem)

```
auth        ← usado por TODOS (protege as rotas via get_usuario_logado)
categorias  ← (nenhuma dependência de outro domínio)
fornecedores← (nenhuma dependência de outro domínio)
clientes    ← (nenhuma dependência de outro domínio)
produtos    ← (nenhuma dependência de outro domínio)
formas_pagamento ← (nenhuma dependência de outro domínio)
tipos_conta ← (nenhuma dependência de outro domínio, cadastrado mas ainda não usado em compra/venda)
financeiro  ← formas_pagamento (usa FormaPagamento.gerar_datas_vencimento)
compras     ← produtos, fornecedores, formas_pagamento, financeiro
vendas      ← produtos, clientes, formas_pagamento, financeiro
             (vendas/repository.py também importa clientes.models.Cliente,
              só para o JOIN da regra "3 vendas por CPF por mês" - RNF-P004)
relatorios  ← vendas, compras (só usa os repositórios prontos, não tem entidade própria)
```

Não há dependência circular: `categorias`/`fornecedores`/`clientes`/
`produtos`/`formas_pagamento`/`tipos_conta` não importam nada de outro
domínio de negócio (só de `nucleo`), e a cadeia
`compras/vendas → financeiro → formas_pagamento` só anda numa direção.

## Fluxo de uma requisição

```
requisição HTTP
      │
      ▼
<dominio>/controller.py   ──usa──►  <dominio>/schemas.py (valida entrada / formata saída)
      │
      │ Depends(...) (montado no próprio controller.py do domínio,
      │               podendo importar Depends de outros domínios)
      ▼
<dominio>/repository.py  ◄──usa──  <dominio>/service.py
      │                                  │
      │                                  │ chama métodos do(s) repositório(s)
      ▼                                  ▼
app/database.py (get_db)  ◄──usa──  <dominio>/repository.py
      │
      ▼
   PostgreSQL (SisCom_comercial_prog2_seuNome)
```

## Mapeamento dos requisitos do PDF

- **RF001-RF005** (cadastros + produto com categoria obrigatória):
  `categorias/`, `fornecedores/`, `clientes/`, `produtos/`,
  `formas_pagamento/`, `tipos_conta/` — cada um com seus 4 endpoints
  (POST/GET/GET-id/DELETE).
- **RF006/RF007** (venda/compra com vários produtos): `Venda.itens` /
  `Compra.itens`, mapeados como `relationship()` em `database.py`.
- **RF008** (produto-fornecedor N:N): tabela `produto_fornecedor` em `database.py`.
- **RF009/RF010** (gerar conta a pagar/receber): `Financeiro.gerar(...)`
  (em `financeiro/models.py`), chamado por `compras/service.py` e
  `vendas/service.py`.
- **RF011** (dar baixa): `financeiro/service.py` →
  `POST /financeiro/parcelas/{id}/baixa`.
- **RF012/RF013** (relatórios com filtro): `relatorios/service.py` →
  `GET /relatorios/vendas` e `GET /relatorios/compras`.
- **RF014** (relatório de contas): `financeiro/service.py` →
  `GET /financeiro/contas`.
- **RF015/RNF-S001** (controle de usuário/acesso autorizado):
  `auth/service.py` + `Depends(get_usuario_logado)`, de `auth/controller.py`,
  usado em todo endpoint protegido de todo domínio.
- **RF016** (todo método mexe no banco): só `<dominio>/repository.py` e
  `database.py` tocam o SQLAlchemy - o resto do sistema nunca escreve SQL.
- **RNF-P001-P007** (estoque, limite de CPF, valores): comportamento na
  própria entidade `Produto` (`produtos/models.py`) e na consulta de
  `vendas/repository.py` (limite por CPF), orquestrados pelos Services.
- **RNF-P009/P010/P011** (financeiro/parcelas por forma de pagamento):
  `Financeiro.gerar` (`financeiro/models.py`) +
  `FormaPagamento.gerar_datas_vencimento` (`formas_pagamento/models.py`).
- **RNF-S002** (logs por método): middleware HTTP em `app/main.py` (grava em `siscom.log`).
- **RNF-T004** (estrutura em camadas/módulos): a árvore de pastas acima
  — camadas dentro de cada domínio, domínios separados entre si.

## Como rodar

```bash
poetry install
poetry run uvicorn app.main:app --reload
```

Depois abra **http://127.0.0.1:8000/docs**. Login inicial (criado
automaticamente): `admin` / `admin123`.

O uso de cada endpoint (o que mandar, o que cada regra recusa e por
quê) está descrito em [`regras-de-uso.md`](./regras-de-uso.md) — esse
guia não mudou, porque as rotas e o comportamento da API continuam
exatamente os mesmos; só a organização interna dos arquivos mudou.

## Adaptações por ser Python (em vez de Java/Hibernate/Maven/log4j)

- SQLAlchemy 2.0 no lugar do Hibernate/JPA, Poetry no lugar do Maven,
  `logging` no lugar do log4j (RNF-T001/T005).
- **RNF-P008** (JasperReport): os relatórios saem como JSON estruturado
  pela API; gerar PDF ficaria a cargo de quem consome a API, ou de uma
  lib como `reportlab`, se precisar no futuro.
- Autenticação usa um token simples em memória (não JWT assinado), para
  manter o exemplo didático sem dependências extras.
