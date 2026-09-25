# SisCom App (Flutter)

App cliente para o backend **SisCom** (FastAPI). Consome a API por
HTTP/JSON — não duplica nenhuma regra de negócio, só chama os
endpoints que já existem em `app/*/controller.py` do backend.

## Como rodar

1. Suba o backend primeiro:

   ```bash
   poetry install
   poetry run uvicorn app.main:app --reload
   ```

2. Ajuste `lib/core/config.dart` com o endereço onde o backend está
   rodando (o comentário no arquivo explica cada caso — emulador
   Android, simulador iOS, celular físico etc.).

3. No projeto Flutter:

   ```bash
   flutter pub get
   flutter run
   ```

4. Login padrão (criado sozinho pelo backend na primeira execução):
   `admin` / `admin123`.

## Estrutura

```
lib/
├── main.dart                    # tema + decide login/home (_PortaoDeAcesso)
├── core/
│   ├── config.dart               # URL base da API
│   └── api/
│       ├── api_client.dart       # get/post/postForm/delete + token (SharedPreferences)
│       └── api_exception.dart
├── features/
│   ├── auth/
│   │   ├── auth_service.dart     # chama /auth/login e /auth/eu
│   │   └── auth_provider.dart    # estado global de sessão (ChangeNotifier)
│   └── produtos/                 # domínio-modelo — implementado por completo
│       ├── produto.dart          # espelha app/produtos/schemas.py
│       ├── produto_service.dart  # espelha app/produtos/controller.py
│       ├── produtos_list_screen.dart
│       └── produto_form_screen.dart
└── screens/
    ├── login_screen.dart
    └── home_screen.dart          # NavigationDrawer com os 10 domínios do backend
```

## Como adicionar os outros domínios

O backend tem 10 domínios (`auth` já está pronto; faltam
`categorias`, `fornecedores`, `clientes`, `formas_pagamento`,
`tipos_conta`, `compras`, `vendas`, `financeiro`, `relatorios`).
`produtos/` é o modelo a copiar para cada um:

1. Crie `lib/features/<dominio>/<entidade>.dart` — o modelo, espelhando
   o `schemas.py` daquele domínio no backend.
2. Crie `<entidade>_service.dart` — um método por rota do
   `controller.py` correspondente.
3. Crie as telas (`_list_screen.dart`, `_form_screen.dart`) copiando
   o padrão de `produtos/`.
4. Em `lib/screens/home_screen.dart`, troque o `builder: null` do
   item correspondente pelo `builder: (_) => Sua NovaListScreen()`.

Domínios com relacionamento (ex.: compras/vendas com itens de
produto, financeiro com parcelas) vão precisar de telas um pouco mais
ricas que o CRUD simples de Produtos — mas o cliente HTTP
(`ApiClient`) e o padrão de tela (FutureBuilder + serviço) continuam
os mesmos.

## Observação

O endpoint de Produtos no backend ainda não tem rota de edição (só
criar/listar/buscar/excluir) — por isso o app também não tem tela de
editar produto. Se adicionar um `PUT /produtos/{id}` no backend, é só
adicionar `atualizar()` no `ProdutoService` e um botão de editar na
lista.
