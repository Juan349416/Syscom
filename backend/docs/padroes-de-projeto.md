# SisCom — padrões de projeto aplicados

Mapa de onde cada padrão vive no código, que problema resolve e como demonstrar.
Todos os caminhos são relativos a `backend/app/`.

## Resumo

| Categoria | Padrão | Onde | Problema que resolve |
|---|---|---|---|
| Criacional | **Factory Method** | `criacionais/factory_method/fabrica_de_repositorios.py`, `criador_de_conta.py` | Um único ponto sabe criar repositórios; compra gera conta *a pagar* e venda gera conta *a receber* sem `if` |
| Estrutural | **Composite** | `estruturais/composite/relatorio.py` | Relatório que contém relatórios (consolidado) tratado como um relatório simples |
| Estrutural | **Facade** | `estruturais/facade/comercial_facade.py` | O controller conhece um objeto, não cinco services |
| Estrutural | **Adapter** | `estruturais/adapter/exportadores.py` | `csv` e `json` falam interfaces diferentes; o sistema fala uma só |
| Estrutural | **Decorator** | `estruturais/decorator/repositorio_com_log.py` | Log de cada chamada a repositório (RNF-S002) sem tocar nos repositórios |
| Comportamental | **Chain of Responsibility** | `comportamentais/chain_of_responsibility/` | Cada regra de venda/compra é um elo; regra nova não engorda o service |
| Comportamental | **Strategy** | `comportamentais/strategy/parcelamento.py`, `senha.py` | Política de parcelamento e algoritmo de senha viram objetos trocáveis |
| Comportamental | **Observer** | `comportamentais/observer/` | Log e alerta de estoque reagem à venda sem o service conhecê-los |
| Arquitetura | **Service Layer** | `arquitetura/service_layer/` + `dominios/*/service.py` | Um método por caso de uso; único lugar que orquestra e decide a transação |
| Arquitetura | **Repository** | `arquitetura/repository/base.py` + `dominios/*/repository.py` | Esconde o SQL: tabela vira coleção de objetos |
| Arquitetura | **Injeção de Dependência** | `arquitetura/injecao_dependencia/providers.py` | A árvore sessão → UoW → fábrica → fachada é montada fora das classes; testável por *override* |
| Arquitetura | **Unit of Work** | `arquitetura/unit_of_work/unidade_de_trabalho.py` | Venda inteira numa transação só; ninguém chama `commit()` na mão |

## Como as peças se encaixam

```
controller ──Depends──► ComercialFacade ───► VendaService
                         (Facade)             (Service Layer)
                                                │
              ┌─────────────────────────────────┼─────────────────────────────┐
              ▼                                 ▼                             ▼
   Chain of Responsibility            with self.uow:  (Unit of Work)   Observer: anuncia
   valida cliente, forma, CPF,           ├─ fabrica.vendas()  ◄── Factory Method
   produtos, estoque                     │    └ RepositorioComLog ◄── Decorator
                                         │       └ VendaRepositorio ◄── Repository
                                         └─ CriadorDeContaAReceber ◄── Factory Method
                                              └ PagamentoAVista/APrazo ◄── Strategy
```

## Criacionais

### Factory Method
Dois usos, ambos com o formato clássico *Creator abstrato → ConcreteCreator*:

1. **`FabricaDeRepositorios.criar(tipo)`** é o método-fábrica; `FabricaSQLAlchemy` o implementa
   sobre uma `Session` e guarda o que já criou (mesma sessão ⇒ mesma transação).
   Antes eram onze funções `get_*_repositorio` quase idênticas e services que recebiam
   cinco repositórios soltos. Agora o service escreve `self.fabrica.produtos()`.
2. **`CriadorDeConta._novo_financeiro()`** é o método-fábrica; `CriadorDeContaAPagar`
   (compra, `compra_id`) e `CriadorDeContaAReceber` (venda, `venda_id`) o implementam.
   O roteiro comum (validar valor, criar, pedir parcelas à Strategy) fica na classe-base.

*Demonstração:* `test_factory_method_*` em `testes/test_padroes.py`.

## Estruturais

### Composite
`ComponenteDeRelatorio` é a interface; `FolhaDeRelatorio` (vendas, compras, a receber, a pagar)
e `RelatorioComposto` a implementam. O composto soma os totais dos filhos recursivamente:

```
Resultado consolidado
├── Movimento do período   (Vendas − Compras)
└── Pendências financeiras (A receber − A pagar)
```

Quem consome (service, exportador) não distingue folha de composto. Endpoint:
`GET /relatorios/consolidado`. *Demonstração:* `test_composite_*`.

### Facade
`ComercialFacade` expõe um método por caso de uso (`registrar_venda`, `dar_baixa_em_parcela`,
`relatorio_consolidado`...), cria os services sob demanda e todos sobre a mesma `UnidadeDeTrabalho`.
Não tem regra de negócio, só delega. Os controllers de auth, compras, vendas, financeiro e
relatórios dependem só dela. *Demonstração:* `test_facade_*`.

### Adapter
O sistema quer `exportador.exportar(titulo, colunas, linhas) -> bytes`. `AdaptadorCsv` embrulha
`csv.writer` (que quer `writerow(lista)`) e `AdaptadorJson` embrulha `json.dumps`. PDF/XLSX
(o JasperReports da versão Java) seria mais um adaptador. Endpoint:
`GET /relatorios/exportar?relatorio=...&formato=csv|json`. *Demonstração:* `test_adapter_*`.

### Decorator
`RepositorioComLog` tem a mesma interface de `Repositorio`, registra cada chamada (e o tempo)
e delega. Os métodos específicos de cada domínio passam por `__getattr__`, então
`contar_vendas_do_mes_por_cpf` também é registrado sem escrever uma linha por método.
A fábrica de produção embrulha todo repositório com ele (`registrar_chamadas=True`).
O log registra a *chamada*, não promete que a transação deu commit.
*Demonstração:* `test_decorator_*`.

## Comportamentais

### Chain of Responsibility
`Elo` encadeia validações que levantam erro de domínio ou passam o contexto adiante.
Venda: `ClienteDeveExistir → FormaDePagamentoDeveExistir → LimiteDeVendasPorCpf →
ProdutosDevemExistir → EstoqueDeveSerSuficiente`. Compra: `FornecedorDeveExistir →
FormaDePagamentoDeveExistir → ProdutosDevemExistir` (dois elos são reaproveitados de `comum.py`).
Regra nova = classe nova. *Demonstração:* `test_chain_*` (inclui criar um elo novo no teste).

### Strategy
- **Parcelamento** (`PagamentoAVista`, `PagamentoAPrazo`): a sobra de centavos vai para a última
  parcela, então 100,00 em 3x dá 33,33 + 33,33 + 33,34 e a soma sempre fecha.
- **Senha** (`HashSha256`, `HashBcrypt`): o `AuthService` recebe a estratégia pelo construtor; para
  usar bcrypt, `get_estrategia_de_senha()` devolve `HashBcrypt()` e mais nada muda.

*Demonstração:* `test_strategy_*`.

### Observer
Os services só *anunciam* (`venda.registrada`, `compra.registrada`, `parcela.baixada`,
`usuario.logado`, `usuario.cadastrado`). `AssinanteDeLog` grava em `siscom.log` e
`AssinanteDeEstoqueBaixo` alerta estoque ≤ 5, sem que o `VendaService` saiba. Um assinante que
quebra não derruba a venda. A inscrição acontece em `main.py` (`registrar_assinantes_padrao`).
*Demonstração:* `test_observer_*`.

## De arquitetura

### Service Layer
`ServiceBase` (uow, fábrica, publicador) é a base de todos os services; `CadastroService` usa
Template Method para os seis cadastros simples (cada domínio só declara o repositório e, se
precisar, o gancho `validar_antes_de_criar`, como `ProdutoService` faz para RF005).
Services nunca importam FastAPI e nunca sabem o que é HTTP.

### Repository
`Repositorio` (interface) e `RepositorioSQLAlchemy` (CRUD genérico). Cada domínio herda e só
declara `classe_entidade`. Repositório **nunca** dá commit.

### Injeção de Dependência
Nenhuma classe cria as próprias dependências. `providers.py` monta a árvore com `Depends`:
`get_sessao → get_uow → get_fabrica → get_fachada`; `fornecer_servico(ClasseDoService)` é uma
fábrica de dependências para os cadastros. Em teste, `app.dependency_overrides[get_fachada] = ...`
troca um elo sem mexer em controller nem service. *Demonstração:*
`test_injecao_de_dependencia_*` (roda o controller de vendas sem banco).

### Unit of Work
`with self.uow:` — saiu sem erro, commit; estourou, rollback. Aceita `with` aninhado (só o mais
externo comita). *Demonstração:* `test_unit_of_work_*`.

## O que mudou além dos padrões

- **Fim da duplicação.** Havia dois sistemas lado a lado: `app/comercial/` (com os padrões, mas
  que o `main.py` não usava) e as pastas por domínio (que rodavam, mas sem padrão algum). Os dois
  foram unificados em `app/dominios/` + as quatro pastas de padrões. Removidos: `app/comercial/`,
  `app/usuarios/` (pela metade, não registrado), `app/seguranca.py`, o `service.py` solto na raiz
  do backend e as sobras de Flutter (`.dart_tool`, `pubspec.*`) dentro de `backend/`.
- **Erros → HTTP em um lugar só** (`main.py`, `STATUS_POR_ERRO`); os controllers perderam os `try/except`.
- **Baixa dupla de parcela** agora é recusada com 409 (o teste de fluxo já esperava isso; o código
  que rodava não implementava).
- **Builder saiu.** Era o único padrão do código antigo que não está na lista pedida; sua função
  (montar `Financeiro` + parcelas) passou ao Factory Method `CriadorDeConta`.
- **Dois recursos novos** existem *porque* Composite e Adapter precisavam de um uso real:
  `GET /relatorios/consolidado` e `GET /relatorios/exportar`. As demais rotas não mudaram.

## Padrões considerados e deixados de fora

Sem problema correspondente, padrão vira ruído e o professor costuma perguntar o porquê:
**Singleton** só aparece onde já havia estado compartilhado de fato (`Configuracao`, publicador de
eventos, cofre de tokens) e não está na lista pedida, então não é apresentado como padrão do trabalho;
**Command** (não há desfazer nem fila) e **State** (a parcela só tem pendente/paga).
