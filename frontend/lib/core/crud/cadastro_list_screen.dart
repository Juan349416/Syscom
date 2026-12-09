import 'package:flutter/material.dart';

import '../api/api_exception.dart';
import '../widgets/barra_pesquisa.dart';
import 'cadastro_config.dart';
import 'cadastro_form_screen.dart';
import 'cadastro_service.dart';

/// Lista genérica de um cadastro. É exibida dentro do Scaffold da
/// HomeScreen (que já tem AppBar e menu), por isso não tem AppBar própria.
class CadastroListScreen extends StatefulWidget {
  final CadastroConfig config;

  const CadastroListScreen({super.key, required this.config});

  @override
  State<CadastroListScreen> createState() => _CadastroListScreenState();
}

class _CadastroListScreenState extends State<CadastroListScreen> {
  late final CadastroService _service;
  final _busca = TextEditingController();
  // null = ainda não pesquisou: a lista só carrega ao apertar "Pesquisar".
  Future<List<Map<String, dynamic>>>? _futuro;

  @override
  void initState() {
    super.initState();
    _service = CadastroService(widget.config);
  }

  @override
  void dispose() {
    _busca.dispose();
    super.dispose();
  }

  Future<List<Map<String, dynamic>>> _buscar() async {
    final filtro = _busca.text;
    final todos = await _service.listar();
    return todos
        .where((i) => contemTexto(filtro, [
              widget.config.tituloDoItem(i),
              widget.config.subtituloDoItem?.call(i),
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
    if (_futuro != null) _pesquisar();
  }

  /// Sem [item] abre o formulário de criação; com [item], o de edição.
  Future<void> _abrirFormulario({Map<String, dynamic>? item}) async {
    final salvo = await Navigator.of(context).push<bool>(
      MaterialPageRoute(
        builder: (_) => CadastroFormScreen(config: widget.config, item: item),
      ),
    );
    if (salvo == true) _recarregar();
  }

  Future<void> _excluir(Map<String, dynamic> item) async {
    final config = widget.config;
    final confirmar = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('Excluir ${config.singular}'),
        content: Text('Excluir "${config.tituloDoItem(item)}"?'),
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
      await _service.excluir(item['id'] as int);
      _recarregar();
    } on ApiException catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text(e.message)));
      }
    }
  }

  Widget _mensagem(String texto) => ListView(
        children: [
          const SizedBox(height: 80),
          Center(child: Text(texto)),
        ],
      );

  @override
  Widget build(BuildContext context) {
    final config = widget.config;
    return Scaffold(
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () => _abrirFormulario(),
        icon: const Icon(Icons.add),
        label: Text(config.novo),
      ),
      body: Column(
        children: [
          BarraPesquisa(controller: _busca, onPesquisar: _pesquisar),
          Expanded(child: _resultado(config)),
        ],
      ),
    );
  }

  Widget _resultado(CadastroConfig config) {
    if (_futuro == null) {
      return _mensagem('Use o botão Pesquisar para listar ${config.titulo.toLowerCase()}.');
    }
    return RefreshIndicator(
        onRefresh: () async => _pesquisar(),
        child: FutureBuilder<List<Map<String, dynamic>>>(
          future: _futuro,
          builder: (context, snapshot) {
            if (snapshot.connectionState == ConnectionState.waiting) {
              return const Center(child: CircularProgressIndicator());
            }
            if (snapshot.hasError) {
              final erro = snapshot.error;
              return _mensagem(erro is ApiException
                  ? erro.message
                  : 'Erro ao carregar ${config.titulo.toLowerCase()}: $erro');
            }
            final itens = snapshot.data ?? [];
            if (itens.isEmpty) {
              return _mensagem('Nenhum resultado em ${config.titulo}.');
            }
            return ListView.separated(
              padding: const EdgeInsets.only(bottom: 88),
              itemCount: itens.length,
              separatorBuilder: (_, _) => const Divider(height: 1),
              itemBuilder: (context, i) {
                final item = itens[i];
                final subtitulo = config.subtituloDoItem?.call(item);
                return ListTile(
                  leading: Icon(config.icone),
                  title: Text(config.tituloDoItem(item)),
                  subtitle: subtitulo == null || subtitulo.isEmpty
                      ? null
                      : Text(subtitulo),
                  onTap: () => _abrirFormulario(item: item),
                  trailing: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      IconButton(
                        icon: const Icon(Icons.edit_outlined),
                        tooltip: 'Editar',
                        onPressed: () => _abrirFormulario(item: item),
                      ),
                      IconButton(
                        icon: const Icon(Icons.delete_outline),
                        tooltip: 'Excluir',
                        onPressed: () => _excluir(item),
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
