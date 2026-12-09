import 'package:flutter/material.dart';

/// Barra com campo de texto + botão "Pesquisar". As telas de cadastro só
/// carregam a lista quando o botão é apertado (ou Enter no teclado).
/// Texto vazio = listar tudo.
class BarraPesquisa extends StatelessWidget {
  final TextEditingController controller;
  final String dica;
  final VoidCallback onPesquisar;

  const BarraPesquisa({
    super.key,
    required this.controller,
    required this.onPesquisar,
    this.dica = 'Digite para filtrar (vazio lista tudo)',
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 8),
      child: Row(
        children: [
          Expanded(
            child: TextField(
              controller: controller,
              textInputAction: TextInputAction.search,
              onSubmitted: (_) => onPesquisar(),
              decoration: InputDecoration(
                hintText: dica,
                prefixIcon: const Icon(Icons.search),
                isDense: true,
                border: const OutlineInputBorder(),
              ),
            ),
          ),
          const SizedBox(width: 12),
          FilledButton.icon(
            onPressed: onPesquisar,
            icon: const Icon(Icons.search),
            label: const Text('Pesquisar'),
          ),
        ],
      ),
    );
  }
}

/// Texto filtrado sem diferenciar maiúsculas/minúsculas.
bool contemTexto(String filtro, Iterable<String?> campos) {
  final f = filtro.trim().toLowerCase();
  if (f.isEmpty) return true;
  return campos.any((c) => (c ?? '').toLowerCase().contains(f));
}
