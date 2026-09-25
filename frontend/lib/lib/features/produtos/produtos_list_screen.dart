import 'package:flutter/material.dart';

import '../../core/api/api_exception.dart';
import 'produto.dart';
import 'produto_form_screen.dart';
import 'produto_service.dart';

class ProdutosListScreen extends StatefulWidget {
  const ProdutosListScreen({super.key});

  @override
  State<ProdutosListScreen> createState() => _ProdutosListScreenState();
}

class _ProdutosListScreenState extends State<ProdutosListScreen> {
  final _service = ProdutoService();
  late Future<List<Produto>> _futuro;

  @override
  void initState() {
    super.initState();
    _futuro = _service.listar();
  }

  void _recarregar() {
    setState(() => _futuro = _service.listar());
  }

  Future<void> _abrirFormulario() async {
    final criado = await Navigator.of(context).push<bool>(
      MaterialPageRoute(builder: (_) => const ProdutoFormScreen()),
    );
    if (criado == true) _recarregar();
  }

  Future<void> _excluir(Produto produto) async {
    final confirmar = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Excluir produto'),
        content: Text('Excluir "${produto.nome}"?'),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(false),
            child: const Text('Cancelar'),
          ),
          FilledButton(
            onPressed: () => Navigator.of(context).pop(true),
            child: const Text('Excluir'),
          ),
        ],
      ),
    );
    if (confirmar != true) return;
    try {
      await _service.excluir(produto.id!);
      _recarregar();
    } on ApiException catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.message)));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Produtos')),
      floatingActionButton: FloatingActionButton(
        onPressed: _abrirFormulario,
        child: const Icon(Icons.add),
      ),
      body: RefreshIndicator(
        onRefresh: () async => _recarregar(),
        child: FutureBuilder<List<Produto>>(
          future: _futuro,
          builder: (context, snapshot) {
            if (snapshot.connectionState == ConnectionState.waiting) {
              return const Center(child: CircularProgressIndicator());
            }
            if (snapshot.hasError) {
              final mensagem = snapshot.error is ApiException
                  ? (snapshot.error as ApiException).message
                  : 'Erro ao carregar produtos';
              return ListView(
                children: [
                  const SizedBox(height: 80),
                  Center(child: Text(mensagem)),
                ],
              );
            }
            final produtos = snapshot.data ?? [];
            if (produtos.isEmpty) {
              return ListView(
                children: const [
                  SizedBox(height: 80),
                  Center(child: Text('Nenhum produto cadastrado ainda.')),
                ],
              );
            }
            return ListView.separated(
              itemCount: produtos.length,
              separatorBuilder: (_, __) => const Divider(height: 1),
              itemBuilder: (context, i) {
                final p = produtos[i];
                return ListTile(
                  title: Text(p.nome),
                  subtitle: Text(
                    'Categoria ${p.categoriaId} · estoque: ${p.qtdeEstoque} · preço médio: R\$ ${p.precoMedio?.toStringAsFixed(2) ?? '-'}',
                  ),
                  trailing: IconButton(
                    icon: const Icon(Icons.delete_outline),
                    onPressed: () => _excluir(p),
                  ),
                );
              },
            );
          },
        ),
      ),
    );
  }
}
