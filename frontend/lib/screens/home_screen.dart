import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../core/crud/cadastro_config.dart';
import '../core/crud/cadastro_list_screen.dart';
import '../features/auth/auth_provider.dart';
import '../features/cadastros/cadastros.dart';
import '../features/financeiro/financeiro_screen.dart';
import '../features/produtos/produtos_list_screen.dart';
import '../features/relatorios/relatorios_screen.dart';
import '../features/transacoes/transacoes.dart';
import '../features/transacoes/transacoes_list_screen.dart';
import '../features/usuarios/usuarios_screen.dart';

/// Cada item representa um domínio do backend (app/<dominio>/ na API).
/// `builder == null` significa "ainda não implementado". Itens com
/// `somenteAdmin` só aparecem no menu para o perfil administrador.
class _ItemMenu {
  final String titulo;
  final IconData icone;
  final WidgetBuilder? builder;
  final bool somenteAdmin;

  const _ItemMenu(this.titulo, this.icone, this.builder, {this.somenteAdmin = false});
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
  _ItemMenu(
    transacaoCompra.titulo,
    transacaoCompra.icone,
    (_) => TransacoesListScreen(key: ValueKey(transacaoCompra.caminho), config: transacaoCompra),
  ),
  _ItemMenu(
    transacaoVenda.titulo,
    transacaoVenda.icone,
    (_) => TransacoesListScreen(key: ValueKey(transacaoVenda.caminho), config: transacaoVenda),
  ),
  _ItemMenu('Financeiro', Icons.receipt_long_outlined, (_) => const FinanceiroScreen()),
  _ItemMenu('Relatórios', Icons.bar_chart_outlined, (_) => const RelatoriosScreen()),
  _ItemMenu(
    'Usuários',
    Icons.manage_accounts_outlined,
    (_) => const UsuariosScreen(),
    somenteAdmin: true,
  ),
];

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _indiceSelecionado = 0;

  void _selecionar(List<_ItemMenu> itens, int indice) {
    Navigator.of(context).pop(); // fecha o drawer
    final item = itens[indice];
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
    final ehAdmin = auth.usuario?.isAdmin ?? false;
    final itens = _itensMenu.where((i) => ehAdmin || !i.somenteAdmin).toList();
    final itemAtual = itens[_indiceSelecionado < itens.length ? _indiceSelecionado : 0];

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
                      '${auth.usuario!.nome} · ${auth.usuario!.perfilRotulo}',
                      style: TextStyle(color: Theme.of(context).colorScheme.onPrimary),
                    ),
                ],
              ),
            ),
            for (int i = 0; i < itens.length; i++)
              ListTile(
                leading: Icon(itens[i].icone),
                title: Text(itens[i].titulo),
                selected: i == _indiceSelecionado,
                enabled: itens[i].builder != null || i == _indiceSelecionado,
                onTap: () => _selecionar(itens, i),
              ),
          ],
        ),
      ),
      body: itemAtual.builder!(context),
    );
  }
}
