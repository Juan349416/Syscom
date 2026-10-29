import 'package:flutter/material.dart';

import '../formatacao.dart';

/// Campo que mostra uma data e abre o seletor ao tocar.
/// Com [limpavel], aparece um "x" para voltar a "sem data" (filtros).
class CampoData extends StatelessWidget {
  final String rotulo;
  final DateTime? valor;
  final ValueChanged<DateTime?> onChanged;
  final bool limpavel;
  final DateTime? primeiraData;
  final DateTime? ultimaData;

  const CampoData({
    super.key,
    required this.rotulo,
    required this.valor,
    required this.onChanged,
    this.limpavel = false,
    this.primeiraData,
    this.ultimaData,
  });

  Future<void> _escolher(BuildContext context) async {
    final escolhida = await showDatePicker(
      context: context,
      initialDate: valor ?? DateTime.now(),
      firstDate: primeiraData ?? DateTime(2000),
      lastDate: ultimaData ?? DateTime(2100),
    );
    if (escolhida != null) onChanged(escolhida);
  }

  @override
  Widget build(BuildContext context) {
    final podeLimpar = limpavel && valor != null;
    return InkWell(
      onTap: () => _escolher(context),
      child: InputDecorator(
        decoration: InputDecoration(
          labelText: rotulo,
          suffixIcon: podeLimpar
              ? IconButton(
                  icon: const Icon(Icons.clear),
                  tooltip: 'Limpar',
                  onPressed: () => onChanged(null),
                )
              : const Icon(Icons.calendar_today_outlined, size: 20),
        ),
        child: Text(valor == null ? 'Selecionar' : dataBr(valor!)),
      ),
    );
  }
}
