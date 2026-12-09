import 'package:flutter/material.dart';

import '../../core/api/api_exception.dart';
import '../../core/formatacao.dart';
import '../../core/widgets/campo_data.dart';
import '../../core/widgets/estado_carga.dart';
import 'financeiro_service.dart';

const _pagar = 0;
const _receber = 1;
const _parcelaPendente = 0;

/// Contas a pagar e a receber geradas pelas compras e vendas, com as
/// parcelas de cada uma e a ação de dar baixa.
class FinanceiroScreen extends StatefulWidget {
  const FinanceiroScreen({super.key});

  @override
  State<FinanceiroScreen> createState() => _FinanceiroScreenState();
}

class _FinanceiroScreenState extends State<FinanceiroScreen> {
  final _service = FinanceiroService();
  late Future<List<Map<String, dynamic>>> _futuro;

  int? _tipo; // null = todas
  DateTime? _inicio;
  DateTime? _fim;

  @override
  void initState() {
    super.initState();
    _futuro = _buscar();
  }

  Future<List<Map<String, dynamic>>> _buscar() => _service.contas(
        inicio: _inicio,
        fim: _fim,
        pagarOuReceber: _tipo,
      );

  void _recarregar() {
    setState(() {
      _futuro = _buscar();
    });
  }

  DateTime get _hoje {
    final agora = DateTime.now();
    return DateTime(agora.year, agora.month, agora.day);
  }

  bool _pendente(Map<String, dynamic> parcela) => parcela['status'] == _parcelaPendente;

  bool _vencida(Map<String, dynamic> parcela) {
    final venc = lerData(parcela['data_vencimento']);
    return _pendente(parcela) && venc != null && venc.isBefore(_hoje);
  }

  List<Map<String, dynamic>> _parcelasDe(Map<String, dynamic> conta) =>
      (conta['parcelas'] as List? ?? const [])
          .map((p) => Map<String, dynamic>.from(p as Map))
          .toList()
        ..sort((a, b) => (a['n_parcela'] as int).compareTo(b['n_parcela'] as int));

  Future<void> _darBaixa(Map<String, dynamic> conta, Map<String, dynamic> parcela, int total) async {
    final aPagar = conta['pagar_ou_receber'] == _pagar;
    var data = _hoje;
    final confirmou = await showDialog<bool>(
      context: context,
      builder: (context) => StatefulBuilder(
        builder: (context, setLocal) => AlertDialog(
          title: Text(aPagar ? 'Registrar pagamento' : 'Registrar recebimento'),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('Parcela ${parcela['n_parcela']}/$total · '
                  '${moeda(numero(parcela['valor_final']))}'),
              const SizedBox(height: 16),
              CampoData(
                rotulo: aPagar ? 'Data do pagamento' : 'Data do recebimento',
                valor: data,
                ultimaData: DateTime.now(),
                onChanged: (d) {
                  if (d != null) setLocal(() => data = d);
                },
              ),
            ],
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(context).pop(false),
              child: const Text('Cancelar'),
            ),
            FilledButton(
              onPressed: () => Navigator.of(context).pop(true),
              child: const Text('Confirmar'),
            ),
          ],
        ),
      ),
    );
    if (confirmou != true) return;
    try {
      await _service.darBaixa(parcela['id'] as int, data);
      _recarregar();
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(aPagar ? 'Pagamento registrado.' : 'Recebimento registrado.')),
        );
      }
    } on ApiException catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.message)));
      }
    }
  }

  Widget _filtros() {
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 0),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          SegmentedButton<int?>(
            showSelectedIcon: false,
            segments: const [
              ButtonSegment<int?>(value: null, label: Text('Todas')),
              ButtonSegment<int?>(value: _pagar, label: Text('A pagar')),
              ButtonSegment<int?>(value: _receber, label: Text('A receber')),
            ],
            selected: {_tipo},
            onSelectionChanged: (s) {
              _tipo = s.first;
              _recarregar();
            },
          ),
          const SizedBox(height: 8),
          Row(
            children: [
              Expanded(
                child: CampoData(
                  rotulo: 'Conta de',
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
                  rotulo: 'Conta até',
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
        ],
      ),
    );
  }

  Widget _resumo(List<Map<String, dynamic>> contas) {
    double pagarPendente = 0;
    double receberPendente = 0;
    int vencidas = 0;
    for (final c in contas) {
      for (final p in _parcelasDe(c)) {
        if (!_pendente(p)) continue;
        final valor = numero(p['valor_final']);
        if (c['pagar_ou_receber'] == _pagar) {
          pagarPendente += valor;
        } else {
          receberPendente += valor;
        }
        if (_vencida(p)) vencidas++;
      }
    }
    final saldo = receberPendente - pagarPendente;
    final erro = Theme.of(context).colorScheme.error;
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 8),
      child: Wrap(
        spacing: 12,
        runSpacing: 12,
        children: [
          SizedBox(
            width: 170,
            child: CartaoTotal(rotulo: 'A pagar (pendente)', valor: moeda(pagarPendente)),
          ),
          SizedBox(
            width: 170,
            child: CartaoTotal(rotulo: 'A receber (pendente)', valor: moeda(receberPendente)),
          ),
          SizedBox(
            width: 170,
            child: CartaoTotal(
              rotulo: 'Saldo previsto',
              valor: moeda(saldo),
              cor: saldo < 0 ? erro : null,
            ),
          ),
          if (vencidas > 0)
            SizedBox(
              width: 170,
              child: CartaoTotal(
                rotulo: 'Parcelas vencidas',
                valor: '$vencidas',
                cor: erro,
              ),
            ),
        ],
      ),
    );
  }

  Widget _contaTile(Map<String, dynamic> conta) {
    final tema = Theme.of(context);
    final aPagar = conta['pagar_ou_receber'] == _pagar;
    final parcelas = _parcelasDe(conta);
    final pendentes = parcelas.where(_pendente).length;
    final total = parcelas.fold<double>(0, (s, p) => s + numero(p['valor_final']));
    final origem = conta['compra_id'] != null
        ? 'Compra nº ${conta['compra_id']}'
        : conta['venda_id'] != null
            ? 'Venda nº ${conta['venda_id']}'
            : 'Conta nº ${conta['id']}';
    final algumaVencida = parcelas.any(_vencida);

    return ExpansionTile(
      leading: Icon(
        aPagar ? Icons.arrow_circle_up_outlined : Icons.arrow_circle_down_outlined,
        color: aPagar ? tema.colorScheme.error : tema.colorScheme.primary,
      ),
      title: Text('$origem · ${aPagar ? 'A pagar' : 'A receber'}'),
      subtitle: Text(
        '${dataBrDeIso(conta['data_conta'])} · ${parcelas.length} '
        '${parcelas.length == 1 ? 'parcela' : 'parcelas'} · '
        '${pendentes == 0 ? 'quitada' : '$pendentes pendente${pendentes == 1 ? '' : 's'}'}'
        '${algumaVencida ? ' · há vencida' : ''}',
        style: algumaVencida ? TextStyle(color: tema.colorScheme.error) : null,
      ),
      trailing: Text(moeda(total), style: const TextStyle(fontWeight: FontWeight.bold)),
      children: [
        for (final p in parcelas)
          ListTile(
            dense: true,
            leading: CircleAvatar(
              radius: 14,
              child: Text('${p['n_parcela']}', style: const TextStyle(fontSize: 12)),
            ),
            title: Text(moeda(numero(p['valor_final']))),
            subtitle: Text(
              _pendente(p)
                  ? '${_vencida(p) ? 'Venceu' : 'Vence'} em ${dataBrDeIso(p['data_vencimento'])}'
                  : '${aPagar ? 'Paga' : 'Recebida'} em ${dataBrDeIso(p['data_pagamento'])}',
              style: _vencida(p) ? TextStyle(color: tema.colorScheme.error) : null,
            ),
            trailing: _pendente(p)
                ? TextButton(
                    onPressed: () => _darBaixa(conta, p, parcelas.length),
                    child: Text(aPagar ? 'Pagar' : 'Receber'),
                  )
                : const Chip(
                    label: Text('Quitada'),
                    visualDensity: VisualDensity.compact,
                  ),
          ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        _filtros(),
        Expanded(
          child: RefreshIndicator(
            onRefresh: () async => _recarregar(),
            child: FutureBuilder<List<Map<String, dynamic>>>(
              future: _futuro,
              builder: (context, snapshot) {
                if (snapshot.connectionState == ConnectionState.waiting) {
                  return const Center(child: CircularProgressIndicator());
                }
                if (snapshot.hasError) {
                  return MensagemVazia(mensagemDeErro(snapshot.error!),
                      icone: Icons.error_outline);
                }
                final contas = snapshot.data ?? [];
                if (contas.isEmpty) {
                  return const MensagemVazia(
                    'Nenhuma conta encontrada. As contas são geradas ao registrar compras e vendas.',
                    icone: Icons.receipt_long_outlined,
                  );
                }
                return ListView(
                  physics: const AlwaysScrollableScrollPhysics(),
                  padding: const EdgeInsets.only(bottom: 24),
                  children: [
                    _resumo(contas),
                    for (final c in contas) ...[
                      const Divider(height: 1),
                      _contaTile(c),
                    ],
                  ],
                );
              },
            ),
          ),
        ),
      ],
    );
  }
}
