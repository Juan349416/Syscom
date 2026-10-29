import 'package:flutter/material.dart';

import '../../core/formatacao.dart';
import 'transacao_config.dart';

/// Uma compra/venda já registrada, expansível para mostrar os itens.
/// Usada na lista de Compras/Vendas e na tela de Relatórios.
class TransacaoTile extends StatelessWidget {
  final TransacaoConfig config;
  final Map<String, dynamic> item;
  final Map<int, String> parceiros;
  final Map<int, String> produtos;

  const TransacaoTile({
    super.key,
    required this.config,
    required this.item,
    required this.parceiros,
    required this.produtos,
  });

  @override
  Widget build(BuildContext context) {
    final itens = (item['itens'] as List? ?? const [])
        .map((e) => Map<String, dynamic>.from(e as Map))
        .toList();
    final parceiroId = item[config.parceiroChave] as int?;
    final nomeParceiro = parceiros[parceiroId] ?? '#$parceiroId';
    final qtdeItens = itens.length;

    return ExpansionTile(
      leading: Icon(config.icone),
      title: Text('${config.parceiroRotulo}: $nomeParceiro'),
      subtitle: Text(
        '${dataBrDeIso(item[config.dataChave])} · '
        '$qtdeItens ${qtdeItens == 1 ? 'item' : 'itens'} · '
        '${config.singular} nº ${item['id']}',
      ),
      trailing: Text(
        moeda(numero(item['valor_total'])),
        style: const TextStyle(fontWeight: FontWeight.bold),
      ),
      childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 12),
      expandedCrossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final i in itens)
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 3),
            child: Row(
              children: [
                Expanded(
                  child: Text(
                    '${i['quantidade']}x ${produtos[i['produto_id']] ?? 'Produto #${i['produto_id']}'}',
                  ),
                ),
                Text('${moeda(numero(i['valor_unitario']))}  =  '
                    '${moeda(numero(i['quantidade']) * numero(i['valor_unitario']))}'),
              ],
            ),
          ),
      ],
    );
  }
}
