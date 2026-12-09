# SisCom - Regras de negócio e arquitetura

Estudo de caso IFG Jataí (Programação II). Backend em FastAPI, organizado em
**dois eixos**:

1. **Domínios de negócio** (`app/dominios/`): cada pasta é uma parte do
   negócio, com seu próprio `models.py`, `schemas.py`, `repository.py`,
   `service.py` e `controller.py`.
2. **Padrões de projeto**, agrupados por categoria: `criacionais/`,
   `estruturais/`, `comportamentais/` e `arquitetura/`. Cada padrão tem
   a sua pasta. A tabela completa (o quê, onde e por quê) está em
   [`padroes-de-projeto.md`](./padroes-de-projeto.md).

```
app/
├── main.py                 # compõe a aplicação: routers, observadores, erro -> HTTP
├── config.py               # configuração única (URL do banco, limites, admin inicial)
├── database.py             # engine, tabelas e Data Mapper (entidade <-> tabela)
├── nucleo/erros.py         # hierarquia de exceções de negócio
│
├── criacionais/
│   └── factory_method/     # FabricaDeRepositorios, CriadorDeConta (a pagar / a receber)
├── estruturais/
│   ├── composite/          # relatório consolidado (árvore de relatórios)
│   ├── facade/             # ComercialFacade: porta única dos casos de uso
│   ├── adapter/            # exportadores CSV / JSON
│   └── decorator/          # RepositorioComLog
├── comportamentais/
│   ├── chain_of_responsibility/  # regras de venda e de compra, uma por elo
│   ├── strategy/           # parcelamento (à vista / a prazo) e hash de senha
│   └── observer/           # publicador de eventos + log + alerta de estoque
├── arquitetura/
│   ├── service_layer/      # ServiceBase + CadastroService (Template Method)
│   ├── repository/         # interface Repositorio + RepositorioSQLAlchemy
│   ├── unit_of_work/       # UnidadeDeTrabalho (with ... commit/rollback)
│   └── injecao_dependencia/# providers.py: a árvore de Depends
│
└── dominios/
    ├── auth/               # Usuario, login, tokens (RF015)
    ├── categorias/  fornecedores/  clientes/  tipos_conta/  formas_pagamento/
    ├── produtos/           # cadastro + regras de estoque/preço médio (RF004/RF005)
    ├── compras/            # RF007/RF009
    ├── vendas/             # RF006/RF010
    ├── financeiro/         # RF011/RF014 — contas a pagar/receber
    └── relatorios/         # RF012/RF013 + consolidado + exportação
```

## Como cada domínio se organiza por dentro

```
app/dominios/<dominio>/
├── models.py       # a(s) entidade(s) de domínio (dataclass pura) + suas regras próprias
├── schemas.py      # DTOs Pydantic de entrada/saída da API
├── repository.py   # as consultas (Repository) - estende RepositorioSQLAlchemy
├── service.py      # o(s) caso(s) de uso (Service Layer)
└── controller.py   # as rotas: só traduz HTTP <-> Service/Facade
```

O `controller.py` **não monta nada**: quem entrega o service (ou a fachada) já
pronto é a injeção de dependências (`arquitetura/injecao_dependencia/providers.py`),
e quem traduz recusa de negócio em código HTTP é o `app/main.py`
(`NaoEncontradoError` → 404, `EstoqueInsuficienteError` → 409, ...). Por isso
os controllers não têm `try/except`.

## Fluxo de uma requisição

```
requisição HTTP
      │
      ▼
dominios/<x>/controller.py   ──valida/formata com──►  schemas.py (DTO)
      │  Depends(get_fachada)  (injeção de dependências)
      ▼
ComercialFacade (Facade)  ──►  Service (Service Layer)
                                   ├── Chain of Responsibility   valida o pedido
                                   ├── Unit of Work              abre a transação
                                   ├── Factory Method + Strategy monta conta e parcelas
                                   ├── Repositório (via Fábrica; Decorator de log)
                                   └── Observer                  anuncia o que aconteceu
      │
      ▼
database.py (engine + Data Mapper)  ──►  PostgreSQL / SQLite
```

## Dependências entre domínios

```
auth             ← usado por TODOS (protege as rotas via get_usuario_logado)
categorias, fornecedores, clientes, produtos, formas_pagamento, tipos_conta
                 ← nenhuma dependência de outro domínio
financeiro       ← formas_pagamento (a Strategy lê a forma para parcelar)
compras          ← produtos, fornecedores, formas_pagamento, financeiro
vendas           ← produtos, clientes, formas_pagamento, financeiro
relatorios       ← vendas, compras, financeiro (só usa repositórios prontos)
```

Não há dependência circular (há um teste simples disso: todo módulo de `app/`
importa isoladamente). `compras/vendas → financeiro → formas_pagamento` só
anda numa direção.

## Mapeamento dos requisitos do PDF

- **RF001-RF005** (cadastros + produto com categoria obrigatória):
  `categorias/`, `fornecedores/`, `clientes/`, `produtos/`,
  `formas_pagamento/`, `tipos_conta/` — cada um com seus 5 endpoints
  (POST/GET/GET-id/PUT/DELETE).
- **RF006/RF007** (venda/compra com vários produtos): `Venda.itens` /
  `Compra.itens`, mapeados como `relationship()` em `database.py`.
- **RF008** (produto-fornecedor N:N): tabela `produto_fornecedor` em `database.py`.
- **RF009/RF010** (gerar conta a pagar/receber): Factory Method
  `CriadorDeContaAPagar` / `CriadorDeContaAReceber`
  (`criacionais/factory_method/criador_de_conta.py`), chamados por
  `compras/service.py` e `vendas/service.py`.
- **RF011** (dar baixa): `financeiro/service.py` →
  `POST /financeiro/parcelas/{id}/baixa`.
- **RF012/RF013** (relatórios com filtro): `relatorios/service.py` →
  `GET /relatorios/vendas` e `GET /relatorios/compras`.
- **RF014** (relatório de contas): `financeiro/service.py` →
  `GET /financeiro/contas`.
- **RF015/RNF-S001** (controle de usuário/acesso autorizado):
  `dominios/auth/service.py` + `Depends(get_usuario_logado)`, de
  `arquitetura/injecao_dependencia/providers.py`, usado em todo endpoint
  protegido de todo domínio.
- **RF016** (todo método mexe no banco): só `<dominio>/repository.py`, a base
  `arquitetura/repository/base.py`, a Unit of Work e `database.py` tocam o SQLAlchemy - o resto do sistema nunca escreve SQL.
- **RNF-P001-P007** (estoque, limite de CPF, valores): comportamento na
  própria entidade `Produto` (`produtos/models.py`), na consulta de
  `vendas/repository.py` (limite por CPF) e nos elos da corrente de
  validação (`comportamentais/chain_of_responsibility/`), orquestrados pelos Services.
- **RNF-P009/P010/P011** (financeiro/parcelas por forma de pagamento):
  Strategy de parcelamento (`comportamentais/strategy/parcelamento.py`).
- **RNF-S002** (logs por método): middleware HTTP em `app/main.py`, Decorator
  `RepositorioComLog` (cada chamada a repositório) e `AssinanteDeLog` (Observer),
  tudo gravado em `siscom.log`.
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
guia continua valendo: as rotas e o comportamento da API são os mesmos; só
a organização interna dos arquivos mudou (e entraram `GET /relatorios/consolidado`
e `GET /relatorios/exportar`).

## Adaptações por ser Python (em vez de Java/Hibernate/Maven/log4j)

- SQLAlchemy 2.0 no lugar do Hibernate/JPA, Poetry no lugar do Maven,
  `logging` no lugar do log4j (RNF-T001/T005).
- **RNF-P008** (JasperReport): os relatórios saem como JSON estruturado
  pela API e podem ser exportados em CSV/JSON (`GET /relatorios/exportar`,
  padrão Adapter). Para PDF basta escrever mais um adaptador sobre uma lib
  como `reportlab` (`estruturais/adapter/exportadores.py`).
- Autenticação usa um token simples em memória (não JWT assinado), para
  manter o exemplo didático sem dependências extras.
