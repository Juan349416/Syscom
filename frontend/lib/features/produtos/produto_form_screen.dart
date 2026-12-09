import 'package:flutter/material.dart';

import '../../core/api/api_exception.dart';
import '../../core/crud/cadastro_form_screen.dart';
import '../../core/crud/cadastro_service.dart';
import '../cadastros/cadastros.dart';
import 'produto.dart';
import 'produto_service.dart';

/// Cria um produto ou, se [produto] for informado, edita o existente (PUT).
class ProdutoFormScreen extends StatefulWidget {
  final Produto? produto;

  const ProdutoFormScreen({super.key, this.produto});

  @override
  State<ProdutoFormScreen> createState() => _ProdutoFormScreenState();
}

class _ProdutoFormScreenState extends State<ProdutoFormScreen> {
  final _formKey = GlobalKey<FormState>();
  final _service = ProdutoService();

  final _nomeCtrl = TextEditingController();
  final _categoriasService = CadastroService(cadastroCategorias);
  List<Map<String, dynamic>>? _categorias;
  String? _erroCategorias;
  int? _categoriaId;
  final _qtdeCtrl = TextEditingController(text: '0');

  bool _salvando = false;
  String? _erro;

  @override
  void initState() {
    super.initState();
    final p = widget.produto;
    if (p != null) {
      _nomeCtrl.text = p.nome;
      _qtdeCtrl.text = p.qtdeEstoque.toString();
      _categoriaId = p.categoriaId;
    }
    _carregarCategorias();
  }

  Future<void> _carregarCategorias() async {
    try {
      final lista = await _categoriasService.listar();
      if (mounted) {
        setState(() {
          _categorias = lista;
          // categoria que não existe mais (foi excluída): limpa a seleção
          if (_categoriaId != null &&
              !lista.any((c) => c['id'] == _categoriaId)) {
            _categoriaId = null;
          }
          // com uma única categoria, já deixa selecionada
          if (_categoriaId == null && lista.length == 1) {
            _categoriaId = lista.first['id'] as int;
          }
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() => _erroCategorias = 'Não foi possível carregar as categorias: $e');
      }
    }
  }

  /// Abre o cadastro de categoria sem sair do formulário de produto
  /// e recarrega a lista quando uma categoria é criada.
  Future<void> _cadastrarCategoria() async {
    final criada = await Navigator.of(context).push<bool>(
      MaterialPageRoute(
        builder: (_) => CadastroFormScreen(config: cadastroCategorias),
      ),
    );
    if (criada == true && mounted) {
      setState(() {
        _categorias = null;
        _erroCategorias = null;
      });
      await _carregarCategorias();
    }
  }

  @override
  void dispose() {
    _nomeCtrl.dispose();
    _qtdeCtrl.dispose();
    super.dispose();
  }

  Future<void> _salvar() async {
    if (!_formKey.currentState!.validate()) return;
    // Se não há categorias, o dropdown nem aparece e o validator não roda:
    // sem esta checagem, `_categoriaId!` estourava "Unexpected null value".
    final categoriaId = _categoriaId;
    if (categoriaId == null) {
      setState(() => _erro = 'Selecione uma categoria antes de salvar. '
          'Se não houver nenhuma, cadastre uma primeiro.');
      return;
    }
    setState(() {
      _salvando = true;
      _erro = null;
    });
    try {
      final produto = Produto(
        nome: _nomeCtrl.text.trim(),
        categoriaId: categoriaId,
        qtdeEstoque: int.parse(_qtdeCtrl.text),
      );
      final existente = widget.produto;
      if (existente == null) {
        await _service.criar(produto);
      } else {
        await _service.atualizar(existente.id!, produto);
      }
      if (mounted) Navigator.of(context).pop(true);
    } on ApiException catch (e) {
      setState(() => _erro = e.message);
    } catch (e) {
      setState(() => _erro = 'Não foi possível salvar: $e');
    } finally {
      if (mounted) setState(() => _salvando = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(widget.produto == null ? 'Novo produto' : 'Editar produto'),
      ),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Form(
          key: _formKey,
          child: ListView(
            children: [
              TextFormField(
                controller: _nomeCtrl,
                decoration: const InputDecoration(labelText: 'Nome'),
                validator: (v) =>
                    (v == null || v.trim().isEmpty) ? 'Informe o nome' : null,
              ),
              const SizedBox(height: 12),
              if (_erroCategorias != null)
                Text(_erroCategorias!,
                    style: TextStyle(color: Theme.of(context).colorScheme.error))
              else if (_categorias == null)
                const LinearProgressIndicator()
              else if (_categorias!.isEmpty)
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text(
                      'Nenhuma categoria cadastrada. '
                      'Cadastre uma para poder criar produtos.',
                    ),
                    const SizedBox(height: 8),
                    OutlinedButton.icon(
                      onPressed: _cadastrarCategoria,
                      icon: const Icon(Icons.add),
                      label: const Text('Cadastrar categoria'),
                    ),
                  ],
                )
              else
                DropdownButtonFormField<int>(
                  initialValue: _categoriaId,
                  decoration: const InputDecoration(labelText: 'Categoria'),
                  items: [
                    for (final c in _categorias!)
                      DropdownMenuItem<int>(
                        value: c['id'] as int,
                        child: Text(c['nome'].toString()),
                      ),
                  ],
                  onChanged: (v) => setState(() => _categoriaId = v),
                  validator: (v) => v == null ? 'Selecione uma categoria' : null,
                ),
              const SizedBox(height: 12),
              TextFormField(
                controller: _qtdeCtrl,
                decoration:
                    const InputDecoration(labelText: 'Quantidade em estoque'),
                keyboardType: TextInputType.number,
                validator: (v) => (int.tryParse(v ?? '') == null)
                    ? 'Informe um número válido'
                    : null,
              ),
              if (_erro != null) ...[
                const SizedBox(height: 16),
                Text(_erro!, style: TextStyle(color: Theme.of(context).colorScheme.error)),
              ],
              const SizedBox(height: 24),
              FilledButton(
                onPressed: (_salvando || _categorias == null || _categorias!.isEmpty)
                    ? null
                    : _salvar,
                child: _salvando
                    ? const SizedBox(
                        height: 18,
                        width: 18,
                        child: CircularProgressIndicator(strokeWidth: 2),
                      )
                    : const Text('Salvar'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
