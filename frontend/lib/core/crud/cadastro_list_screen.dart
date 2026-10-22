import 'package:flutter/material.dart';

import '../api/api_exception.dart';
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
  late Future<List<Map<String, dynamic>>> _futuro;

  @override
  void initState() {
    super.initState();
    _service = CadastroService(widget.config);
    _futuro = _service.listar();
  }

  void _recarregar() {
    setState(() => _futuro = _service.listar());
  }

  Future<void> _abrirFormulario() async {
    final criado = await Navigator.of(context).push<bool>(
      MaterialPageRoute(
        builder: (_) => CadastroFormScreen(config: widget.config),
      ),
    );
    if (criado == true) _recarregar();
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
        onPressed: _abrirFormulario,
        icon: const Icon(Icons.add),
        label: Text(config.novo),
      ),
      body: RefreshIndicator(
        onRefresh: () async => _recarregar(),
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
              return _mensagem('Nenhum cadastro em ${config.titulo} ainda.');
            }
            return ListView.separated(
              padding: const EdgeInsets.only(bottom: 88),
              itemCount: itens.length,
              separatorBuilder: (_, __) => const Divider(height: 1),
              itemBuilder: (context, i) {
                final item = itens[i];
                final subtitulo = config.subtituloDoItem?.call(item);
                return ListTile(
                  leading: Icon(config.icone),
                  title: Text(config.tituloDoItem(item)),
                  subtitle: subtitulo == null || subtitulo.isEmpty
                      ? null
                      : Text(subtitulo),
                  trailing: IconButton(
                    icon: const Icon(Icons.delete_outline),
                    tooltip: 'Excluir',
                    onPressed: () => _excluir(item),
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
