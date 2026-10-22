import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../core/crud/cadastro_config.dart';
import '../core/crud/cadastro_list_screen.dart';
import '../features/auth/auth_provider.dart';
import '../features/cadastros/cadastros.dart';
import '../features/produtos/produtos_list_screen.dart';

/// Cada item representa um domínio do backend (app/<dominio>/ na API).
/// `builder == null` significa "ainda não implementado" — segue o
/// mesmo padrão de Produtos quando for a vez de cada um.
class _ItemMenu {
  final String titulo;
  final IconData icone;
  final WidgetBuilder? builder;

  const _ItemMenu(this.titulo, this.icone, this.builder);
}

/// Cria o item de menu de um cadastro simples. A `key` faz o Flutter
/// recriar a tela (e recarregar a lista) ao trocar de um cadastro para outro.
_ItemMenu _cadastro(CadastroConfig config) => _ItemMenu(
      config.titulo,
      config.icone,
      (_) => CadastroListScreen(key: ValueKey(config.caminho), config: config),
    );

final _itensMenu = <_ItemMenu>[
  _ItemMenu('Produtos', Icons.inventory_2_outlined, (_) => const ProdutosListScreen()),
  _cadastro(cadastroCategorias),
  _cadastro(cadastroFornecedores),
  _cadastro(cadastroClientes),
  _cadastro(cadastroFormasPagamento),
  _cadastro(cadastroTiposConta),
  const _ItemMenu('Compras', Icons.shopping_cart_outlined, null),
  const _ItemMenu('Vendas', Icons.point_of_sale_outlined, null),
  const _ItemMenu('Financeiro', Icons.receipt_long_outlined, null),
  const _ItemMenu('Relatórios', Icons.bar_chart_outlined, null),
];

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _indiceSelecionado = 0;

  void _selecionar(int indice) {
    Navigator.of(context).pop(); // fecha o drawer
    final item = _itensMenu[indice];
    if (item.builder == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('${item.titulo}: tela ainda não implementada')),
      );
      return;
    }
    setState(() => _indiceSelecionado = indice);
  }

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();
    final itemAtual = _itensMenu[_indiceSelecionado];

    return Scaffold(
      appBar: AppBar(
        title: Text(itemAtual.titulo),
        actions: [
          IconButton(
            icon: const Icon(Icons.logout),
            tooltip: 'Sair',
            onPressed: () => context.read<AuthProvider>().logout(),
          ),
        ],
      ),
      drawer: Drawer(
        child: ListView(
          padding: EdgeInsets.zero,
          children: [
            DrawerHeader(
              decoration: BoxDecoration(color: Theme.of(context).colorScheme.primary),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisAlignment: MainAxisAlignment.end,
                children: [
                  Text(
                    'SisCom',
                    style: TextStyle(
                      color: Theme.of(context).colorScheme.onPrimary,
                      fontSize: 22,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  if (auth.usuario != null)
                    Text(
                      '${auth.usuario!.nome} · ${auth.usuario!.perfil}',
                      style: TextStyle(color: Theme.of(context).colorScheme.onPrimary),
                    ),
                ],
              ),
            ),
            for (int i = 0; i < _itensMenu.length; i++)
              ListTile(
                leading: Icon(_itensMenu[i].icone),
                title: Text(_itensMenu[i].titulo),
                selected: i == _indiceSelecionado,
                enabled: _itensMenu[i].builder != null || i == _indiceSelecionado,
                onTap: () => _selecionar(i),
              ),
          ],
        ),
      ),
      body: itemAtual.builder!(context),
    );
  }
}
