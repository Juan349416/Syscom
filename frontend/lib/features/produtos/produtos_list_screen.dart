import 'package:flutter/material.dart';

import '../../core/api/api_exception.dart';
import '../../core/referencias.dart';
import '../../core/widgets/barra_pesquisa.dart';
import '../cadastros/cadastros.dart';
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
  final _busca = TextEditingController();
  // null = ainda não pesquisou: a lista só carrega ao apertar "Pesquisar".
  Future<List<Produto>>? _futuro;
  Map<int, String> _nomesCategorias = {};

  @override
  void initState() {
    super.initState();
    _carregarNomesCategorias();
  }

  @override
  void dispose() {
    _busca.dispose();
    super.dispose();
  }

  Future<List<Produto>> _buscar() async {
    final filtro = _busca.text;
    final todos = await _service.listar();
    return todos
        .where((p) => contemTexto(filtro, [
              p.nome,
              _nomesCategorias[p.categoriaId],
            ]))
        .toList();
  }

  void _pesquisar() {
    setState(() {
      _futuro = _buscar();
    });
  }

  /// Depois de salvar/excluir, refaz a pesquisa só se já houver uma.
  void _recarregar() {
    _carregarNomesCategorias();
    if (_futuro != null) _pesquisar();
  }

  /// Mostra o nome da categoria (e não só o id) na lista.
  Future<void> _carregarNomesCategorias() async {
    try {
      final nomes = await carregarNomes(cadastroCategorias);
      if (mounted) setState(() => _nomesCategorias = nomes);
    } catch (_) {
      // sem os nomes, a lista cai de volta para o id da categoria
    }
  }

  /// Sem [produto] abre o formulário de criação; com [produto], o de edição.
  Future<void> _abrirFormulario({Produto? produto}) async {
    final salvo = await Navigator.of(context).push<bool>(
      MaterialPageRoute(builder: (_) => ProdutoFormScreen(produto: produto)),
    );
    if (salvo == true) _recarregar();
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
      floatingActionButton: FloatingActionButton(
        onPressed: () => _abrirFormulario(),
        child: const Icon(Icons.add),
      ),
      body: Column(
        children: [
          BarraPesquisa(
            controller: _busca,
            onPesquisar: _pesquisar,
            dica: 'Nome ou categoria (vazio lista tudo)',
          ),
          Expanded(child: _resultado()),
        ],
      ),
    );
  }

  Widget _resultado() {
    if (_futuro == null) {
      return ListView(
        children: const [
          SizedBox(height: 80),
          Center(child: Text('Use o botão Pesquisar para listar os produtos.')),
        ],
      );
    }
    return RefreshIndicator(
        onRefresh: () async => _pesquisar(),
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
                  Center(child: Text('Nenhum produto encontrado.')),
                ],
              );
            }
            return ListView.separated(
              itemCount: produtos.length,
              separatorBuilder: (_, _) => const Divider(height: 1),
              itemBuilder: (context, i) {
                final p = produtos[i];
                return ListTile(
                  title: Text(p.nome),
                  subtitle: Text(
                    'Categoria: ${_nomesCategorias[p.categoriaId] ?? p.categoriaId} · estoque: ${p.qtdeEstoque} · preço médio: R\$ ${p.precoMedio?.toStringAsFixed(2) ?? '-'}',
                  ),
                  onTap: () => _abrirFormulario(produto: p),
                  trailing: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      IconButton(
                        icon: const Icon(Icons.edit_outlined),
                        tooltip: 'Editar',
                        onPressed: () => _abrirFormulario(produto: p),
                      ),
                      IconButton(
                        icon: const Icon(Icons.delete_outline),
                        tooltip: 'Excluir',
                        onPressed: () => _excluir(p),
                      ),
                    ],
                  ),
                );
              },
            );
          },
        ),
      );
  }
}
