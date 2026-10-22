# SisCom — padrões de projeto aplicados

Documento de apoio: o que mudou, por quê, e onde cada padrão vive no código.

## Resumo

| # | Padrão | Origem | Arquivo | Problema que resolve |
|---|--------|--------|---------|----------------------|
| 1 | **Singleton** | GoF | `app/config.py`, `app/database.py`, `app/eventos.py`, `service.py` (`GerenciadorDeTokens`) | Uma configuração, uma engine, um publicador de eventos e um cofre de tokens para a aplicação inteira |
| 2 | **Data Mapper** | Fowler | `app/database.py` | Entidades sem uma linha de SQLAlchemy dentro |
| 3 | **Repository** | Fowler | `comercial/repository.py` | Esconde o SQL; o resto do sistema trata tabela como coleção (RF016) |
| 4 | **Template Method** | GoF | `repository.py` (`RepositorioBase`), `service.py` (`CadastroService`) | O roteiro é escrito uma vez; a subclasse preenche só o que muda |
| 5 | **Abstract Factory / Factory Method** | GoF | `comercial/fabricas.py` | Um único ponto sabe construir repositórios; permite fábrica falsa em teste |
| 6 | **Unit of Work** | Fowler | `app/unit_of_work.py` | Venda inteira numa transação só; ninguém chama `commit()` na mão |
| 7 | **Strategy** | GoF | `comercial/estrategias.py` | Política de parcelamento e algoritmo de senha viram objetos trocáveis |
| 8 | **Builder** | GoF | `comercial/builders.py` | Montar `Financeiro` + parcelas passo a passo, de forma legível e validada |
| 9 | **Chain of Responsibility** | GoF | `comercial/validacoes.py` | Cada regra da venda é um elo; regra nova não engorda o service |
| 10 | **Observer** | GoF | `app/eventos.py` | Log e alerta de estoque reagem à venda sem o service conhecê-los |
| 11 | **Service Layer + Facade** | Fowler / GoF | `comercial/service.py` | Um método por caso de uso; é a única porta de entrada do módulo |
| 12 | **DTO** | Fowler | `comercial/schemas.py` | Contrato da API separado do domínio (`UsuarioSaida` sem `senha_hash`) |
| 13 | **Dependency Injection** | — | `comercial/dependencias.py` | O framework monta a árvore sessão → UoW → Fábrica → Service |

## Antes e depois, caso a caso

### 1. O cálculo das parcelas — de método estático a Strategy

Antes, `Financeiro.gerar(...)` fazia tudo: decidia o número de parcelas, calculava
o valor, criava os objetos. Para acrescentar "entrada + 2x" era preciso abrir a
entidade e enfiar mais um `if`.

Agora `PagamentoAVista` e `PagamentoAPrazo` implementam a mesma interface, e
`SeletorDeParcelamento` concentra a única decisão que sobrou. Uma política nova é
uma classe nova — nada do que já funciona é tocado (princípio Aberto/Fechado).

Detalhe corrigido no caminho: a divisão antiga usava `round(total/n, 2)` em todas
as parcelas, então R$ 100,00 em 3× virava R$ 99,99. Agora a sobra de centavos vai
para a última parcela.

### 2. `registrar_venda` — de muro de `if` a corrente

O método antigo validava cliente, forma de pagamento, limite de CPF, existência de
produto e estoque, tudo no mesmo corpo. Agora ele tem cinco linhas de validação:
monta o contexto e manda a corrente validar. As regras estão em
`validacoes.py`, uma classe cada, testáveis isoladamente.

### 3. Os repositórios — de 11 funções repetidas a uma fábrica

O `controller.py` original tinha `get_categoria_repositorio`,
`get_fornecedor_repositorio`, `get_cliente_repositorio`... e mais nove funções
`get_*_service`. Como `CompraService` recebia cinco repositórios soltos no
construtor, qualquer repositório novo mexia em três arquivos.

Com `FabricaDeRepositorios`, o service pede `self.fabrica.produtos()`. E como a
fábrica é abstrata, dá para escrever uma `FabricaEmMemoria` e testar as regras sem
banco nenhum.

### 4. O `commit` — de espalhado a Unit of Work

Antes, cada service chamava `self.db.commit()` no fim. Se alguém esquecesse, a
operação sumia; se commitasse cedo demais, a venda ficava pela metade. Agora
existe `with self.uow:` — sai limpo, commita; estoura exceção, faz rollback.

### 5. O log — de chamada direta a Observer

`RNF-S002` pedia log por operação. Em vez de o service chamar o logger (e amanhã o
e-mail, e depois o painel), ele anuncia `venda.registrada`. Quem se inscreveu
reage. `AssinanteDeEstoqueBaixo` é a prova: ele alerta sobre estoque crítico e o
`VendaService` não sabe que ele existe.

## Correções de bugs feitas junto com o refactor

O código enviado não subia. O que estava quebrado:

- `app/main.py` usava `@app.exception_handler` **antes** de `app = FastAPI()` existir → `NameError`.
- `main.py` usava `log` e `SessionLocal` sem importar; importava `Base` de `database.py`, que não tem `Base`.
- `app/usuarios/models.py` importava esse mesmo `Base` inexistente.
- `app/usuarios/repository.py` terminava com `return usuarios` (a variável se chama `usuario`).
- `app/seguranca.py` estava cortado no meio: prometia `get_current_user` e criação de token no docstring, mas o arquivo acabava em `conferir_senha`. Além disso importava `bcrypt`, `jwt` e `dotenv`, que não estavam no `pyproject.toml`.
- `DATABASE_URL = "sqlite:///./SisCom    "` — o nome do arquivo tinha espaços no fim.
- Havia **dois** sistemas de usuário concorrentes: `app/usuarios/` (declarativo, campo `email`) e o `Usuario` de `comercial/` (imperativo, campo `login`), com duas classes de erro e dois serviços de autenticação.
- Existia a tabela `produto_fornecedor` (RF008), mas nenhum `relationship` a usava.
- `Financeiro.gerar` era chamado com `compra.id` logo depois do `adicionar`, antes de qualquer `flush` garantido pelo service.

Decisão tomada: o pacote `app/usuarios/` e o `app/seguranca.py` foram removidos, e a
autenticação ficou só na versão de `comercial/` (que era a completa, com `perfil` e
seeding de admin). O hash da senha virou Strategy — se você quiser bcrypt de volta,
basta instalar o pacote e injetar `HashBcrypt()` no `AuthService`, sem tocar em mais nada.

## Padrões que eu considerei e deixei de fora

Não vale a pena aplicar padrão sem problema correspondente — isso vira ruído e o
professor costuma cobrar justamente o porquê:

- **Decorator** em repositório (para log de query): o Observer já cobre auditoria.
- **Command** para as operações: faria sentido se houvesse desfazer ou fila de execução.
- **State** para a parcela (pendente → paga): são dois estados e uma transição; um `int` resolve.
- **Adapter**: não há nenhuma biblioteca externa com interface incompatível aqui ainda. Quando entrar geração de PDF (RNF-P008), é exatamente esse o padrão para embrulhar a lib.

## Como demonstrar cada padrão funcionando

```bash
poetry run python testes/test_padroes.py   # Strategy, Builder e regras de entidade, sem banco
poetry run python testes/test_fluxo.py     # login, compra, venda, baixa e relatórios ponta a ponta
```

O `test_padroes.py` é o argumento mais forte na apresentação: aquelas regras de
negócio não podiam ser testadas assim antes, porque dependiam de uma sessão de
banco aberta.
