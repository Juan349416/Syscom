import 'package:flutter/material.dart';

import '../../core/formatacao.dart';
import '../../core/referencias.dart';
import '../../core/widgets/estado_carga.dart';
import '../produtos/produto.dart';
import '../produtos/produto_service.dart';
import 'transacao_config.dart';
import 'transacao_form_screen.dart';
import 'transacao_service.dart';
import 'transacao_tile.dart';

class _Dados {
  final List<Map<String, dynamic>> itens;
  final Map<int, String> parceiros;
  final Map<int, String> produtos;

  _Dados(this.itens, this.parceiros, this.produtos);
}

/// Histórico de compras ou vendas + botão para registrar uma nova.
/// Exibida dentro do Scaffold da HomeScreen (por isso sem AppBar própria).
class TransacoesListScreen extends StatefulWidget {
  final TransacaoConfig config;

  const TransacoesListScreen({super.key, required this.config});

  @override
  State<TransacoesListScreen> createState() => _TransacoesListScreenState();
}

class _TransacoesListScreenState extends State<TransacoesListScreen> {
  late final TransacaoService _service;
  late Future<_Dados> _futuro;

  @override
  void initState() {
    super.initState();
    _service = TransacaoService(widget.config);
    _futuro = _carregar();
  }

  Future<_Dados> _carregar() async {
    final r = await Future.wait<Object>([
      _service.historico(),
      carregarNomes(widget.config.parceiro),
      ProdutoService().listar(),
    ]);
    final produtos = r[2] as List<Produto>;
    return _Dados(
      r[0] as List<Map<String, dynamic>>,
      r[1] as Map<int, String>,
      {for (final p in produtos) p.id!: p.nome},
    );
  }

  void _recarregar() => setState(() => _futuro = _carregar());

  Future<void> _novo() async {
    final criada = await Navigator.of(context).push<Map<String, dynamic>>(
      MaterialPageRoute(
        builder: (_) => TransacaoFormScreen(config: widget.config),
      ),
    );
    if (criada == null) return;
    _recarregar();
    if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(
        content: Text(
          '${widget.config.singular[0].toUpperCase()}${widget.config.singular.substring(1)} '
          'nº ${criada['id']} registrada: ${moeda(numero(criada['valor_total']))}',
        ),
      ));
    }
  }

  @override
  Widget build(BuildContext context) {
    final config = widget.config;
    return Scaffold(
      floatingActionButton: FloatingActionButton.extended(
        onPressed: _novo,
        icon: const Icon(Icons.add),
        label: Text(config.nova),
      ),
      body: RefreshIndicator(
        onRefresh: () async => _recarregar(),
        child: FutureBuilder<_Dados>(
          future: _futuro,
          builder: (context, snapshot) {
            if (snapshot.connectionState == ConnectionState.waiting) {
              return const Center(child: CircularProgressIndicator());
            }
            if (snapshot.hasError) {
              return MensagemVazia(mensagemDeErro(snapshot.error!),
                  icone: Icons.error_outline);
            }
            final dados = snapshot.data!;
            if (dados.itens.isEmpty) {
              return MensagemVazia('Nenhuma ${config.singular} registrada ainda.');
            }
            final total = dados.itens
                .fold<double>(0, (soma, i) => soma + numero(i['valor_total']));
            return ListView.separated(
              padding: const EdgeInsets.only(bottom: 88),
              itemCount: dados.itens.length + 1,
              separatorBuilder: (_, __) => const Divider(height: 1),
              itemBuilder: (context, i) {
                if (i == 0) {
                  return Padding(
                    padding: const EdgeInsets.all(16),
                    child: Row(
                      children: [
                        Expanded(
                          child: CartaoTotal(
                            rotulo: config.titulo,
                            valor: '${dados.itens.length} registradas',
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: CartaoTotal(
                            rotulo: 'Valor total',
                            valor: moeda(total),
                          ),
                        ),
                      ],
                    ),
                  );
                }
                return TransacaoTile(
                  config: config,
                  item: dados.itens[i - 1],
                  parceiros: dados.parceiros,
                  produtos: dados.produtos,
                );
              },
            );
          },
        ),
      ),
    );
  }
}
