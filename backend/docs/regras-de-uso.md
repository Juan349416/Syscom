# SisCom — Regras de uso

Guia prático de **como operar** o backend: o que instalar, em que ordem
cadastrar as coisas, o que cada endpoint aceita e quais regras podem
recusar uma operação.

> Este arquivo descreve o **uso** da API.
> As regras de negócio e o mapeamento dos requisitos do PDF (RF/RNF)
> estão em [`regras-de-negocio.md`](./regras-de-negocio.md).

---

## 1. Instalação e execução

```bash
cp .env.example .env   # ajuste DATABASE_URL (usuario/senha/host/banco)
poetry install
poetry run uvicorn app.main:app --reload
```

- Documentação interativa (Swagger UI): **http://127.0.0.1:8000/docs**
- Verificação rápida de que subiu: `GET /` → `{"sistema": "SisCom", "status": "no ar"}`

### O que acontece na primeira execução

1. As tabelas são criadas automaticamente (`iniciar_banco()` em `app/database.py`).
2. O sistema conecta no PostgreSQL indicado em `DATABASE_URL` (arquivo `.env`;
   veja `.env.example`). O **banco** precisa existir antes — as tabelas o
   sistema cria sozinho. Ex.: `createdb SisCom_comercial_prog2_seuNome`.
3. Se **não existir nenhum usuário**, o sistema cria o administrador padrão:

   | login   | senha      | perfil |
   |---------|------------|--------|
   | `admin` | `admin123` | ADMIN  |

> **Antes de entregar o trabalho:** troque `seuNome` no nome do banco
> (na `DATABASE_URL` do `.env`) pelo seu nome — o padrão exigido é
> `SisCom_comercial_prog2_seuNome`.

Cada requisição é registrada no arquivo **`siscom.log`** (e também no
console), com método, rota, status e tempo de resposta.

---

## 2. Autenticação — obrigatória em tudo

**Todos os endpoints exigem token**, com uma única exceção: `GET /` e o
próprio `POST /auth/login`.

### Passo 1 — obter o token

`POST /auth/login` recebe os dados como **formulário**
(`application/x-www-form-urlencoded`), não como JSON:

```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -d "username=admin&password=admin123"
```

```json
{ "access_token": "6f90f1ab0e8bface2ad2228f83a21140", "token_type": "bearer" }
```

### Passo 2 — usar o token

Mande o token no cabeçalho `Authorization` em **toda** requisição seguinte:

```bash
curl http://127.0.0.1:8000/categorias \
  -H "Authorization: Bearer 6f90f1ab0e8bface2ad2228f83a21140"
```

No Swagger UI (`/docs`), basta clicar no botão **Authorize** e informar
`admin` / `admin123` — o token passa a ser enviado automaticamente.

`GET /auth/eu` devolve quem é o dono do token atual (útil para conferir
se a autenticação está funcionando).

### Regras do token

- O token é guardado **em memória**. Ao reiniciar o servidor, todos os
  tokens anteriores deixam de valer e é preciso logar de novo.
- Não há expiração por tempo, nem *refresh token*.
- Token ausente, inválido ou de uma execução anterior → **401**.
- Hoje **todo usuário autenticado pode fazer tudo**: o campo `perfil`
  (`ADMIN` / `FUNCIONARIO`) existe e é gravado, mas nenhum endpoint
  restringe acesso por perfil.

---

## 3. Ordem de cadastro (importante)

As entidades dependem umas das outras. Seguir esta ordem evita erro 404:

```
1. Categoria          ─┐
2. Produto  ───────────┘ (exige categoria_id de uma categoria existente)
3. Fornecedor            (para poder comprar)
4. Cliente               (para poder vender)
5. Forma de pagamento    (exigida em toda compra e em toda venda)
   ───────────────────────────────────────────────
6. Compra  →  gera automaticamente conta a PAGAR + entrada no estoque
7. Venda   →  gera automaticamente conta a RECEBER + saída do estoque
8. Baixa de parcelas / relatórios
```

---

## 4. Cadastros simples

Os seis cadastros abaixo têm exatamente os **mesmos cinco endpoints**:

| Método | Rota             | O que faz              |
|--------|------------------|------------------------|
| POST   | `/<recurso>`     | cria (devolve **201**) |
| GET    | `/<recurso>`     | lista todos            |
| GET    | `/<recurso>/{id}`| busca um (404 se não existir) |
| PUT    | `/<recurso>/{id}`| edita (devolve **200** e o registro; 404 se não existir) |
| DELETE | `/<recurso>/{id}`| exclui (devolve **204**; 404 se não existir; **409** se estiver em uso) |

Recursos: `/categorias`, `/fornecedores`, `/clientes`, `/produtos`,
`/formas-pagamento`, `/tipos-conta`.

### O que mandar em cada um

```jsonc
// POST /categorias
{ "nome": "Bebidas" }

// POST /fornecedores        (só nome_fantasia é obrigatório)
{ "nome_fantasia": "Distribuidora X", "razao_social": "", "cnpj": "" }

// POST /clientes            (nome e cpf são obrigatórios)
{ "nome": "Maria", "cpf": "111.111.111-11", "rg": "", "endereco": "", "telefone": "" }

// POST /produtos            (categoria_id é obrigatório e deve existir)
{ "nome": "Refrigerante", "categoria_id": 1, "qtde_estoque": 0 }

// POST /formas-pagamento
{ "nome": "3x sem juros", "qtde_parcela": 3, "prazo": 30, "avista_aprazo": 1 }

// POST /tipos-conta
{ "descricao": "Despesa operacional" }
```

### Regras de preenchimento

- **Produto**: você só informa `nome`, `categoria_id` e um estoque
  inicial opcional. Os campos `preco_medio`, `valor_ultima_compra` e
  `valor_ultima_venda` **não são enviados por você** — o sistema calcula
  sozinho a cada compra/venda. Enviar esses campos não tem efeito.
- **Forma de pagamento** — é ela quem define como o financeiro será gerado:
  - `qtde_parcela`: mínimo `1`;
  - `prazo`: **dias entre uma parcela e a seguinte**;
  - `avista_aprazo`: `0` = à vista, `1` = a prazo.

  Exemplos:
  | Configuração | Resultado no financeiro |
  |---|---|
  | `qtde_parcela: 1, prazo: 0` | 1 parcela vencendo **no mesmo dia** da operação |
  | `qtde_parcela: 1, prazo: 30` | 1 parcela vencendo 30 dias depois |
  | `qtde_parcela: 3, prazo: 30` | 3 parcelas: +30, +60 e +90 dias |

  O valor total é dividido igualmente entre as parcelas, arredondado em
  2 casas (em divisões não exatas, a soma das parcelas pode ficar alguns
  centavos diferente do total).

---

## 5. Compras

`POST /compras` → **201**

```json
{
  "fornecedor_id": 1,
  "forma_pagamento_id": 1,
  "data_compra": "2026-09-16",
  "itens": [
    { "produto_id": 1, "quantidade": 100, "valor_unitario": 2.50 }
  ]
}
```

- `data_compra` é **opcional**; se omitida, usa a data de hoje.
- `itens` aceita vários produtos na mesma compra.
- `quantidade` e `valor_unitario` precisam ser **maiores que zero**.

**O que a compra faz automaticamente** (tudo numa única transação):

1. Soma a quantidade ao estoque de cada produto.
2. Atualiza `valor_ultima_compra` do produto.
3. Recalcula o `preco_medio` — é a **média entre o preço médio atual e o
   novo valor unitário**; se o produto ainda não tinha preço médio, passa
   a ser o próprio valor da compra.
4. Cria a **conta a pagar** (`pagar_ou_receber = 0`) com as parcelas
   definidas pela forma de pagamento.

**Não existe limite de estoque para compra** — comprar sempre aumenta.

---

## 6. Vendas

`POST /vendas` → **201**

```json
{
  "cliente_id": 1,
  "forma_pagamento_id": 1,
  "data_venda": "2026-09-16",
  "itens": [
    { "produto_id": 1, "quantidade": 3, "valor_unitario": 5.00 }
  ]
}
```

### Duas regras podem **recusar** a venda (ambas devolvem 409)

1. **Estoque insuficiente** — nenhum item pode deixar o estoque negativo,
   e produto com estoque zerado não pode ser vendido.
2. **Limite de vendas por CPF** — um mesmo CPF pode ter no máximo
   **3 vendas por mês**. A quarta venda do mês é recusada.

A validação acontece **antes de gravar qualquer coisa**: se um único item
falhar, a venda inteira é abortada e nada é alterado no estoque nem no
financeiro. Não há gravação parcial.

**O que a venda faz automaticamente:**

1. Subtrai a quantidade do estoque de cada produto.
2. Atualiza `valor_ultima_venda` do produto.
3. Cria a **conta a receber** (`pagar_ou_receber = 1`) com as parcelas
   da forma de pagamento.

---

## 7. Financeiro

### Consultar contas

`GET /financeiro/contas` — todos os filtros são opcionais e combináveis:

| Parâmetro | Valores |
|---|---|
| `data_inicio` / `data_fim` | `AAAA-MM-DD` |
| `pagar_ou_receber` | `0` = a pagar (compras) · `1` = a receber (vendas) |

```
GET /financeiro/contas?data_inicio=2026-09-01&data_fim=2026-09-30&pagar_ou_receber=1
```

Cada conta vem com a lista de `parcelas`, cada uma com `status`:
**`0` = pendente**, **`1` = paga**.

### Dar baixa numa parcela

`POST /financeiro/parcelas/{id_parcela}/baixa`

```json
{ "data_pagamento": "2026-10-16" }
```

- `data_pagamento` é opcional; omitida ou `null`, usa a data de hoje.
- A baixa é por **parcela**, não pela conta inteira: numa venda em 3x,
  são 3 baixas separadas.
- Dar baixa marca `status = 1` e grava a data do pagamento.

**Cuidados:** não há validação impedindo dar baixa **duas vezes** na
mesma parcela (a segunda simplesmente sobrescreve a data), e não existe
endpoint para **estornar** uma baixa. Desconto e acréscimo existem como
campos no banco, mas ainda não são preenchidos por nenhum endpoint.

---

## 8. Relatórios

| Rota | Filtros opcionais |
|---|---|
| `GET /relatorios/vendas`  | `data_inicio`, `data_fim`, `cliente_id` |
| `GET /relatorios/compras` | `data_inicio`, `data_fim`, `fornecedor_id` |

```
GET /relatorios/vendas?data_inicio=2026-09-01&data_fim=2026-09-30&cliente_id=1
```

Sem nenhum filtro, devolvem tudo. Cada registro traz os `itens` e o
`valor_total` já calculado.

> Esses relatórios também servem como a **listagem** de vendas e compras:
> não existem `GET /vendas` nem `GET /compras`.

---

## 9. Códigos de resposta

| Código | Quando acontece |
|---|---|
| **200** | consulta bem-sucedida |
| **201** | cadastro/compra/venda criada |
| **204** | exclusão concluída (sem conteúdo no corpo) |
| **401** | token ausente, inválido ou de uma execução anterior do servidor |
| **404** | id informado não existe (produto, cliente, fornecedor, forma de pagamento, parcela…) |
| **409** | regra de negócio recusou: **estoque insuficiente** ou **limite de vendas por CPF** |
| **422** | corpo da requisição malformado (campo faltando, quantidade ≤ 0, data inválida) |

A mensagem explicando o motivo sempre vem no campo `detail` da resposta.

---

## 10. Limitações conhecidas

Coisas que **não** existem hoje e que valem saber antes de usar (ou antes
de apresentar o trabalho):

- **Não há endpoint para cadastrar usuários.** A lógica existe no
  `AuthService`, mas nenhuma rota a expõe — só o `admin` criado
  automaticamente consegue entrar.
- **Exclusão de registro em uso** (categoria com produtos, cliente com
  vendas...) é recusada com **409** quando o banco impõe a chave
  estrangeira (PostgreSQL). Em SQLite, que não impõe FK, ela passa e deixa
  registros órfãos.
- **CPF e CNPJ não são validados** (nem formato, nem dígito verificador),
  e CPF duplicado é aceito — o que afeta a regra de limite por CPF.
- **`tipo_conta_id`** existe na tabela `financeiro`, mas nenhuma compra
  ou venda o preenche.
- **Relatórios saem em JSON**, não em PDF.
- O token é simples (não é JWT assinado) e o hash de senha é SHA-256 sem
  *salt* — suficiente para o trabalho, não para produção.
