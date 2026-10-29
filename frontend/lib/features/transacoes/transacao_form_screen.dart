import 'package:flutter/material.dart';

import '../../core/api/api_exception.dart';
import '../../core/crud/cadastro_service.dart';
import '../../core/formatacao.dart';
import '../../core/widgets/campo_data.dart';
import '../cadastros/cadastros.dart';
import '../produtos/produto.dart';
import '../produtos/produto_service.dart';
import 'transacao_config.dart';
import 'transacao_service.dart';

/// Uma linha editável da lista de itens (produto + quantidade + valor).
class _ItemEdicao {
  int? produtoId;
  final qtdeCtrl = TextEditingController(text: '1');
  final valorCtrl = TextEditingController();

  int get quantidade => int.tryParse(qtdeCtrl.text.trim()) ?? 0;
  double get valorUnitario => lerNumero(valorCtrl.text) ?? 0;
  double get subtotal => quantidade * valorUnitario;

  void dispose() {
    qtdeCtrl.dispose();
    valorCtrl.dispose();
  }
}

/// Formulário de nova compra / nova venda. Ao salvar, o backend baixa
/// (venda) ou repõe (compra) o estoque e gera o financeiro conforme a forma
/// de pagamento escolhida. Fecha devolvendo a compra/venda criada.
class TransacaoFormScreen extends StatefulWidget {
  final TransacaoConfig config;

  const TransacaoFormScreen({super.key, required this.config});

  @override
  State<TransacaoFormScreen> createState() => _TransacaoFormScreenState();
}

class _TransacaoFormScreenState extends State<TransacaoFormScreen> {
  final _formKey = GlobalKey<FormState>();
  late final TransacaoService _service;

  bool _carregando = true;
  String? _erroCarga;
  List<Map<String, dynamic>> _parceiros = [];
  List<Map<String, dynamic>> _formas = [];
  List<Produto> _produtos = [];

  int? _parceiroId;
  int? _formaId;
  DateTime _data = DateTime.now();
  final List<_ItemEdicao> _itens = [_ItemEdicao()];

  bool _salvando = false;
  String? _erro;

  @override
  void initState() {
    super.initState();
    _service = TransacaoService(widget.config);
    _carregarReferencias();
  }

  @override
  void dispose() {
    for (final i in _itens) {
      i.dispose();
    }
    super.dispose();
  }

  Future<void> _carregarReferencias() async {
    setState(() {
      _carregando = true;
      _erroCarga = null;
    });
    try {
      final r = await Future.wait<Object>([
        CadastroService(widget.config.parceiro).listar(),
        CadastroService(cadastroFormasPagamento).listar(),
        ProdutoService().listar(),
      ]);
      if (!mounted) return;
      setState(() {
        _parceiros = r[0] as List<Map<String, dynamic>>;
        _formas = r[1] as List<Map<String, dynamic>>;
        _produtos = r[2] as List<Produto>;
        _carregando = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _erroCarga = e is ApiException ? e.message : 'Erro ao carregar dados: $e';
        _carregando = false;
      });
    }
  }

  Produto? _produto(int? id) {
    for (final p in _produtos) {
      if (p.id == id) return p;
    }
    return null;
  }

  double get _total => _itens.fold<double>(0, (soma, i) => soma + i.subtotal);

  Map<String, dynamic>? get _formaEscolhida {
    for (final f in _formas) {
      if (f['id'] == _formaId) return f;
    }
    return null;
  }

  void _adicionarItem() => setState(() => _itens.add(_ItemEdicao()));

  void _removerItem(_ItemEdicao item) {
    setState(() => _itens.remove(item));
    item.dispose();
  }

  void _escolherProduto(_ItemEdicao item, int? id) {
    setState(() {
      item.produtoId = id;
      // sugere o último valor praticado, sem sobrescrever o que o usuário digitou
      final p = _produto(id);
      final sugestao = p == null ? null : widget.config.valorSugerido(p);
      if (item.valorCtrl.text.trim().isEmpty && sugestao != null && sugestao > 0) {
        item.valorCtrl.text = sugestao.toStringAsFixed(2).replaceAll('.', ',');
      }
    });
  }

  Future<void> _salvar() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() {
      _salvando = true;
      _erro = null;
    });
    final config = widget.config;
    try {
      final criada = await _service.registrar({
        config.parceiroChave: _parceiroId,
        'forma_pagamento_id': _formaId,
        config.dataChave: dataIso(_data),
        'itens': [
          for (final i in _itens)
            {
              'produto_id': i.produtoId,
              'quantidade': i.quantidade,
              'valor_unitario': i.valorUnitario,
            },
        ],
      });
      if (mounted) Navigator.of(context).pop(criada);
    } on ApiException catch (e) {
      if (mounted) setState(() => _erro = e.message);
    } catch (e) {
      if (mounted) setState(() => _erro = 'Não foi possível salvar: $e');
    } finally {
      if (mounted) setState(() => _salvando = false);
    }
  }

  String _descricaoForma() {
    final forma = _formaEscolhida;
    if (forma == null) return '';
    final n = (forma['qtde_parcela'] as num?)?.toInt() ?? 1;
    final parcela = _total / (n < 1 ? 1 : n);
    return n <= 1
        ? 'Gera 1 parcela de ${moeda(_total)} no financeiro.'
        : 'Gera $n parcelas de ${moeda(parcela)} no financeiro.';
  }

  Widget _linhaItem(_ItemEdicao item) {
    final config = widget.config;
    final produto = _produto(item.produtoId);
    return Card(
      key: ObjectKey(item),
      margin: const EdgeInsets.only(bottom: 12),
      child: Padding(
        padding: const EdgeInsets.fromLTRB(12, 8, 4, 12),
        child: Column(
          children: [
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Expanded(
                  child: DropdownButtonFormField<int>(
                    isExpanded: true,
                    initialValue: item.produtoId,
                    decoration: const InputDecoration(labelText: 'Produto *'),
                    items: [
                      for (final p in _produtos)
                        DropdownMenuItem<int>(
                          value: p.id,
                          child: Text(
                            config.controlaEstoque
                                ? '${p.nome} (estoque ${p.qtdeEstoque})'
                                : p.nome,
                            overflow: TextOverflow.ellipsis,
                          ),
                        ),
                    ],
                    onChanged: (v) => _escolherProduto(item, v),
                    validator: (v) {
                      if (v == null) return 'Selecione o produto';
                      final repetido =
                          _itens.where((o) => o != item && o.produtoId == v).isNotEmpty;
                      return repetido ? 'Produto já está na lista' : null;
                    },
                  ),
                ),
                IconButton(
                  icon: const Icon(Icons.delete_outline),
                  tooltip: 'Remover item',
                  onPressed: _itens.length > 1 ? () => _removerItem(item) : null,
                ),
              ],
            ),
            Padding(
              padding: const EdgeInsets.only(right: 8),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Expanded(
                    child: TextFormField(
                      controller: item.qtdeCtrl,
                      decoration: InputDecoration(
                        labelText: 'Quantidade *',
                        helperText: config.controlaEstoque && produto != null
                            ? 'Em estoque: ${produto.qtdeEstoque}'
                            : null,
                      ),
                      keyboardType: TextInputType.number,
                      onChanged: (_) => setState(() {}),
                      validator: (v) {
                        final n = int.tryParse((v ?? '').trim());
                        if (n == null || n < 1) return 'Informe 1 ou mais';
                        if (config.controlaEstoque &&
                            produto != null &&
                            n > produto.qtdeEstoque) {
                          return 'Estoque insuficiente (${produto.qtdeEstoque})';
                        }
                        return null;
                      },
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: TextFormField(
                      controller: item.valorCtrl,
                      decoration: const InputDecoration(
                        labelText: 'Valor unitário (R\$) *',
                      ),
                      keyboardType:
                          const TextInputType.numberWithOptions(decimal: true),
                      onChanged: (_) => setState(() {}),
                      validator: (v) {
                        final n = lerNumero(v ?? '');
                        return (n == null || n <= 0) ? 'Informe um valor' : null;
                      },
                    ),
                  ),
                ],
              ),
            ),
            Align(
              alignment: Alignment.centerRight,
              child: Padding(
                padding: const EdgeInsets.only(top: 8, right: 8),
                child: Text('Subtotal: ${moeda(item.subtotal)}'),
              ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final config = widget.config;
    final tema = Theme.of(context);

    Widget corpo;
    if (_carregando) {
      corpo = const Center(child: CircularProgressIndicator());
    } else if (_erroCarga != null) {
      corpo = Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(_erroCarga!, textAlign: TextAlign.center),
              const SizedBox(height: 12),
              OutlinedButton(
                onPressed: _carregarReferencias,
                child: const Text('Tentar de novo'),
              ),
            ],
          ),
        ),
      );
    } else if (_parceiros.isEmpty || _formas.isEmpty || _produtos.isEmpty) {
      final faltam = [
        if (_parceiros.isEmpty) config.parceiro.titulo.toLowerCase(),
        if (_produtos.isEmpty) 'produtos',
        if (_formas.isEmpty) 'formas de pagamento',
      ].join(', ');
      corpo = Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Text(
            'Antes de registrar uma ${config.singular}, cadastre: $faltam.',
            textAlign: TextAlign.center,
          ),
        ),
      );
    } else {
      corpo = Form(
        key: _formKey,
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            DropdownButtonFormField<int>(
              isExpanded: true,
              initialValue: _parceiroId,
              decoration: InputDecoration(labelText: '${config.parceiroRotulo} *'),
              items: [
                for (final p in _parceiros)
                  DropdownMenuItem<int>(
                    value: p['id'] as int,
                    child: Text(config.parceiro.tituloDoItem(p),
                        overflow: TextOverflow.ellipsis),
                  ),
              ],
              onChanged: (v) => setState(() => _parceiroId = v),
              validator: (v) => v == null ? 'Selecione' : null,
            ),
            const SizedBox(height: 12),
            CampoData(
              rotulo: 'Data da ${config.singular}',
              valor: _data,
              onChanged: (d) {
                if (d != null) setState(() => _data = d);
              },
            ),
            const SizedBox(height: 12),
            DropdownButtonFormField<int>(
              isExpanded: true,
              initialValue: _formaId,
              decoration: InputDecoration(
                labelText: 'Forma de pagamento *',
                helperText: _formaId == null ? null : _descricaoForma(),
              ),
              items: [
                for (final f in _formas)
                  DropdownMenuItem<int>(
                    value: f['id'] as int,
                    child: Text(
                      '${cadastroFormasPagamento.tituloDoItem(f)} · '
                      '${cadastroFormasPagamento.subtituloDoItem?.call(f) ?? ''}',
                      overflow: TextOverflow.ellipsis,
                    ),
                  ),
              ],
              onChanged: (v) => setState(() => _formaId = v),
              validator: (v) => v == null ? 'Selecione' : null,
            ),
            const SizedBox(height: 24),
            Text('Itens', style: tema.textTheme.titleMedium),
            const SizedBox(height: 8),
            for (final item in _itens) _linhaItem(item),
            Align(
              alignment: Alignment.centerLeft,
              child: TextButton.icon(
                onPressed: _adicionarItem,
                icon: const Icon(Icons.add),
                label: const Text('Adicionar item'),
              ),
            ),
            const Divider(height: 32),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text('Total', style: tema.textTheme.titleMedium),
                Text(
                  moeda(_total),
                  style: tema.textTheme.titleLarge
                      ?.copyWith(fontWeight: FontWeight.bold),
                ),
              ],
            ),
            if (_erro != null) ...[
              const SizedBox(height: 12),
              Text(_erro!, style: TextStyle(color: tema.colorScheme.error)),
            ],
            const SizedBox(height: 16),
            FilledButton(
              onPressed: _salvando ? null : _salvar,
              child: _salvando
                  ? const SizedBox(
                      height: 18,
                      width: 18,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : Text('Registrar ${config.singular}'),
            ),
          ],
        ),
      );
    }

    return Scaffold(
      appBar: AppBar(title: Text(config.nova)),
      body: corpo,
    );
  }
}
