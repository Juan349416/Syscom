import 'package:flutter/material.dart';

import '../api/api_exception.dart';

/// Texto amigável para qualquer erro vindo de uma chamada à API.
String mensagemDeErro(Object erro) =>
    erro is ApiException ? erro.message : 'Não foi possível carregar: $erro';

/// Mensagem centralizada dentro de um ListView, para o
/// RefreshIndicator (puxar para atualizar) continuar funcionando.
class MensagemVazia extends StatelessWidget {
  final String texto;
  final IconData icone;

  const MensagemVazia(this.texto, {super.key, this.icone = Icons.inbox_outlined});

  @override
  Widget build(BuildContext context) {
    return ListView(
      physics: const AlwaysScrollableScrollPhysics(),
      children: [
        const SizedBox(height: 80),
        Icon(icone, size: 48, color: Theme.of(context).colorScheme.outline),
        const SizedBox(height: 12),
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 24),
          child: Text(texto, textAlign: TextAlign.center),
        ),
      ],
    );
  }
}

/// Cartão de totalizador (ex.: "A pagar · R$ 120,00").
class CartaoTotal extends StatelessWidget {
  final String rotulo;
  final String valor;
  final Color? cor;

  const CartaoTotal({super.key, required this.rotulo, required this.valor, this.cor});

  @override
  Widget build(BuildContext context) {
    final tema = Theme.of(context);
    return Card(
      margin: EdgeInsets.zero,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(rotulo, style: tema.textTheme.labelMedium),
            const SizedBox(height: 4),
            Text(
              valor,
              style: tema.textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.bold,
                color: cor,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
