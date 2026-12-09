import 'package:flutter/material.dart';

import '../../core/api/api_client.dart';
import '../../core/formatacao.dart';
import '../../core/referencias.dart';
import '../../core/widgets/campo_data.dart';
import '../../core/widgets/estado_carga.dart';
import '../cadastros/cadastros.dart';
import '../produtos/produto.dart';
import '../produtos/produto_service.dart';
import '../transacoes/transacao_config.dart';
import '../transacoes/transacao_tile.dart';
import '../transacoes/transacoes.dart';

class _Dados {
  final List<Map<String, dynamic>> vendas;
  final List<Map<String, dynamic>> compras;

  _Dados(this.vendas, this.compras);
}

class _Nomes {
  final Map<int, String> clientes;
  final Map<int, String> fornecedores;
  final Map<int, String> produtos;

  _Nomes(this.clientes, this.fornecedores, this.produtos);
}

/// Relatórios de vendas e de compras com filtros (RF012/RF013) e um resumo
/// do período. Os filtros de período valem para as três abas; o de
/// cliente só para Vendas e o de fornecedor só para Compras.
class RelatoriosScreen extends StatefulWidget {
  const RelatoriosScreen({super.key});

  @override
  State<RelatoriosScreen> createState() => _RelatoriosScreenState();
}

class _RelatoriosScreenState extends State<RelatoriosScreen>
    with SingleTickerProviderStateMixin {
  final _api = ApiClient.instance;
  late final TabController _abas;

  DateTime? _inicio;
  DateTime? _fim;
  int? _clienteId;
  int? _fornecedorId;

  _Nomes? _nomes; // carregado uma vez; os filtros só refazem os relatórios
  late Future<_Dados> _futuro;

  @override
  void initState() {
    super.initState();
    _abas = TabController(length: 3, vsync: this)..addListener(_abaMudou);
    _futuro = _buscar();
    _aoConcluir(_futuro);
  }

  @override
  void dispose() {
    _abas.dispose();
    super.dispose();
  }

  void _abaMudou() {
    // reconstrói só quando a aba termina de trocar (mostra o filtro certo)
    if (!_abas.indexIsChanging) setState(() {});
  }

  Future<List<Map<String, dynamic>>> _relatorio(String caminho, Map<String, String> filtros) async {
    final url = filtros.isEmpty ? caminho : '$caminho?${Uri(queryParameters: filtros).query}';
    final resposta = await _api.get(url) as List;
    final lista = resposta.map((e) => Map<String, dynamic>.from(e as Map)).toList();
    return lista;
  }

  Future<_Dados> _buscar() async {
    final periodo = <String, String>{
      if (_inicio != null) 'data_inicio': dataIso(_inicio!),
      if (_fim != null) 'data_fim': dataIso(_fim!),
    };
    final r = await Future.wait<Object>([
      _relatorio('/relatorios/vendas', {
        ...periodo,
        if (_clienteId != null) 'cliente_id': '$_clienteId',
      }),
      _relatorio('/relatorios/compras', {
        ...periodo,
        if (_fornecedorId != null) 'fornecedor_id': '$_fornecedorId',
      }),
      if (_nomes == null) carregarNomes(cadastroClientes),
      if (_nomes == null) carregarNomes(cadastroFornecedores),
      if (_nomes == null) ProdutoService().listar(),
    ]);
    if (_nomes == null) {
      final produtos = r[4] as List<Produto>;
      _nomes = _Nomes(
        r[2] as Map<int, String>,
        r[3] as Map<int, String>,
        {for (final p in produtos) p.id!: p.nome},
      );
    }
    final vendas = r[0] as List<Map<String, dynamic>>;
    final compras = r[1] as List<Map<String, dynamic>>;
    int maisRecentePrimeiro(Map<String, dynamic> a, Map<String, dynamic> b, String chave) {
      final c = (b[chave] ?? '').toString().compareTo((a[chave] ?? '').toString());
      return c != 0 ? c : (b['id'] as int).compareTo(a['id'] as int);
    }

    vendas.sort((a, b) => maisRecentePrimeiro(a, b, 'data_venda'));
    compras.sort((a, b) => maisRecentePrimeiro(a, b, 'data_compra'));
    return _Dados(vendas, compras);
  }

  void _recarregar() {
    final futuro = _buscar();
    setState(() {
      _futuro = futuro;
    });
    _aoConcluir(futuro);
  }

  /// Os filtros de cliente/fornecedor ficam fora do FutureBuilder; quando os
  /// nomes chegam é preciso redesenhar o cabeçalho para eles aparecerem.
  void _aoConcluir(Future<_Dados> futuro) {
    futuro.then((_) {
      if (mounted) setState(() {});
    }, onError: (_) {});
  }

  /// Puxar para atualizar dentro de cada aba (um RefreshIndicator fora do
  /// TabBarView não recebe a rolagem das listas, que ficam um nível abaixo).
  Widget _comAtualizar(Widget lista) => RefreshIndicator(
        onRefresh: () async => _recarregar(),
        child: lista,
      );

  bool get _temFiltro =>
      _inicio != null || _fim != null || _clienteId != null || _fornecedorId != null;

  void _limpar() {
    _inicio = null;
    _fim = null;
    _clienteId = null;
    _fornecedorId = null;
    _recarregar();
  }

  // ---- filtros --------------------------------------------------------

  Widget _filtroParceiro({
    required String rotulo,
    required Map<int, String> opcoes,
    required int? valor,
    required ValueChanged<int?> onChanged,
  }) {
    final ordenadas = opcoes.entries.toList()
      ..sort((a, b) => a.value.toLowerCase().compareTo(b.value.toLowerCase()));
    return DropdownButtonFormField<int?>(
      key: ValueKey('$rotulo-$valor'),
      isExpanded: true,
      initialValue: valor,
      decoration: InputDecoration(labelText: rotulo),
      items: [
        const DropdownMenuItem<int?>(value: null, child: Text('Todos')),
        for (final e in ordenadas)
          DropdownMenuItem<int?>(
            value: e.key,
            child: Text(e.value, overflow: TextOverflow.ellipsis),
          ),
      ],
      onChanged: onChanged,
    );
  }

  Widget _filtros() {
    final nomes = _nomes;
    final aba = _abas.index;
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 8, 16, 8),
      child: Column(
        children: [
          Row(
            children: [
              Expanded(
                child: CampoData(
                  rotulo: 'De',
                  valor: _inicio,
                  limpavel: true,
                  onChanged: (d) {
                    _inicio = d;
                    _recarregar();
                  },
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: CampoData(
                  rotulo: 'Até',
                  valor: _fim,
                  limpavel: true,
                  onChanged: (d) {
                    _fim = d;
                    _recarregar();
                  },
                ),
              ),
            ],
          ),
          if (nomes != null && aba == 0) ...[
            const SizedBox(height: 8),
            _filtroParceiro(
              rotulo: 'Cliente',
              opcoes: nomes.clientes,
              valor: _clienteId,
              onChanged: (v) {
                _clienteId = v;
                _recarregar();
              },
            ),
          ],
          if (nomes != null && aba == 1) ...[
            const SizedBox(height: 8),
            _filtroParceiro(
              rotulo: 'Fornecedor',
              opcoes: nomes.fornecedores,
              valor: _fornecedorId,
              onChanged: (v) {
                _fornecedorId = v;
                _recarregar();
              },
            ),
          ],
          if (_temFiltro)
            Align(
              alignment: Alignment.centerRight,
              child: TextButton.icon(
                onPressed: _limpar,
                icon: const Icon(Icons.filter_alt_off_outlined),
                label: const Text('Limpar filtros'),
              ),
            ),
        ],
      ),
    );
  }

  // ---- abas ----------------------------------------------------------

  Widget _listaTransacoes(TransacaoConfig config, List<Map<String, dynamic>> itens) {
    final nomes = _nomes!;
    if (itens.isEmpty) {
      return MensagemVazia(
        _temFiltro
            ? 'Nenhuma ${config.singular} encontrada com esses filtros.'
            : 'Nenhuma ${config.singular} registrada ainda.',
        icone: Icons.search_off_outlined,
      );
    }
    final total = itens.fold<double>(0, (s, i) => s + numero(i['valor_total']));
    final media = total / itens.length;
    return ListView.separated(
      physics: const AlwaysScrollableScrollPhysics(),
      padding: const EdgeInsets.only(bottom: 24),
      itemCount: itens.length + 1,
      separatorBuilder: (_, __) => const Divider(height: 1),
      itemBuilder: (context, i) {
        if (i == 0) {
          return Padding(
            padding: const EdgeInsets.fromLTRB(16, 4, 16, 12),
            child: Wrap(
              spacing: 12,
              runSpacing: 12,
              children: [
                SizedBox(
                  width: 170,
                  child: CartaoTotal(rotulo: config.titulo, valor: '${itens.length}'),
                ),
                SizedBox(
                  width: 170,
                  child: CartaoTotal(rotulo: 'Valor total', valor: moeda(total)),
                ),
                SizedBox(
                  width: 170,
                  child: CartaoTotal(rotulo: 'Valor médio', valor: moeda(media)),
                ),
              ],
            ),
          );
        }
        return TransacaoTile(
          config: config,
          item: itens[i - 1],
          parceiros: config == transacaoVenda ? nomes.clientes : nomes.fornecedores,
          produtos: nomes.produtos,
        );
      },
    );
  }

  Widget _resumo(_Dados dados) {
    final nomes = _nomes!;
    final tema = Theme.of(context);
    final totalVendas = dados.vendas.fold<double>(0, (s, v) => s + numero(v['valor_total']));
    final totalCompras = dados.compras.fold<double>(0, (s, c) => s + numero(c['valor_total']));
    final resultado = totalVendas - totalCompras;

    // produtos mais vendidos (por valor) no período
    final porProduto = <int, ({double qtde, double valor})>{};
    for (final v in dados.vendas) {
      for (final i in (v['itens'] as List? ?? const [])) {
        final item = i as Map;
        final id = item['produto_id'] as int;
        final atual = porProduto[id] ?? (qtde: 0.0, valor: 0.0);
        final q = numero(item['quantidade']);
        porProduto[id] = (qtde: atual.qtde + q, valor: atual.valor + q * numero(item['valor_unitario']));
      }
    }
    final ranking = porProduto.entries.toList()
      ..sort((a, b) => b.value.valor.compareTo(a.value.valor));

    return ListView(
      physics: const AlwaysScrollableScrollPhysics(),
      padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
      children: [
        Wrap(
          spacing: 12,
          runSpacing: 12,
          children: [
            SizedBox(
              width: 170,
              child: CartaoTotal(
                rotulo: 'Vendas (${dados.vendas.length})',
                valor: moeda(totalVendas),
              ),
            ),
            SizedBox(
              width: 170,
              child: CartaoTotal(
                rotulo: 'Compras (${dados.compras.length})',
                valor: moeda(totalCompras),
              ),
            ),
            SizedBox(
              width: 170,
              child: CartaoTotal(
                rotulo: 'Vendas − compras',
                valor: moeda(resultado),
                cor: resultado < 0 ? tema.colorScheme.error : null,
              ),
            ),
          ],
        ),
        const SizedBox(height: 8),
        Text(
          'Considera os filtros aplicados. É a diferença entre o vendido e o '
          'comprado no período, não o lucro (não desconta o custo de cada item vendido).',
          style: tema.textTheme.bodySmall,
        ),
        const SizedBox(height: 24),
        Text('Produtos mais vendidos', style: tema.textTheme.titleMedium),
        const SizedBox(height: 8),
        if (ranking.isEmpty)
          const Text('Nenhuma venda no período.')
        else
          for (final e in ranking.take(5))
            ListTile(
              contentPadding: EdgeInsets.zero,
              dense: true,
              title: Text(nomes.produtos[e.key] ?? 'Produto #${e.key}'),
              subtitle: Text('${e.value.qtde.toStringAsFixed(0)} unidades'),
              trailing: Text(
                moeda(e.value.valor),
                style: const TextStyle(fontWeight: FontWeight.bold),
              ),
            ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        TabBar(
          controller: _abas,
          tabs: const [
            Tab(text: 'Vendas'),
            Tab(text: 'Compras'),
            Tab(text: 'Resumo'),
          ],
        ),
        _filtros(),
        const Divider(height: 1),
        Expanded(
          child: FutureBuilder<_Dados>(
            future: _futuro,
            builder: (context, snapshot) {
              if (snapshot.connectionState == ConnectionState.waiting) {
                return const Center(child: CircularProgressIndicator());
              }
              if (snapshot.hasError) {
                return _comAtualizar(MensagemVazia(
                    mensagemDeErro(snapshot.error!),
                    icone: Icons.error_outline));
              }
              final dados = snapshot.data!;
              return TabBarView(
                controller: _abas,
                children: [
                  _comAtualizar(_listaTransacoes(transacaoVenda, dados.vendas)),
                  _comAtualizar(_listaTransacoes(transacaoCompra, dados.compras)),
                  _comAtualizar(_resumo(dados)),
                ],
              );
            },
          ),
        ),
      ],
    );
  }
}
