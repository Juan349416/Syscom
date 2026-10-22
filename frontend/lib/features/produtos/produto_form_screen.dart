import 'package:flutter/material.dart';

import '../../core/api/api_exception.dart';
import '../../core/crud/cadastro_service.dart';
import '../cadastros/cadastros.dart';
import 'produto.dart';
import 'produto_service.dart';

class ProdutoFormScreen extends StatefulWidget {
  const ProdutoFormScreen({super.key});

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
    _carregarCategorias();
  }

  Future<void> _carregarCategorias() async {
    try {
      final lista = await _categoriasService.listar();
      if (mounted) setState(() => _categorias = lista);
    } catch (e) {
      if (mounted) {
        setState(() => _erroCategorias = 'Não foi possível carregar as categorias: $e');
      }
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
    setState(() {
      _salvando = true;
      _erro = null;
    });
    try {
      final produto = Produto(
        nome: _nomeCtrl.text.trim(),
        categoriaId: _categoriaId!,
        qtdeEstoque: int.parse(_qtdeCtrl.text),
      );
      await _service.criar(produto);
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
      appBar: AppBar(title: const Text('Novo produto')),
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
                const Text(
                  'Nenhuma categoria cadastrada. Cadastre uma em "Categorias" antes de criar produtos.',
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
                onPressed: _salvando ? null : _salvar,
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
