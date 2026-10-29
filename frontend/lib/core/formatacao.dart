/// Formatação de valores para a tela (sem depender do pacote intl).

/// 1234.5 -> "R$ 1.234,50"
String moeda(num? valor) {
  if (valor == null) return '-';
  final negativo = valor < 0;
  final partes = valor.abs().toStringAsFixed(2).split('.');
  final inteiro = partes[0];
  final buffer = StringBuffer();
  for (int i = 0; i < inteiro.length; i++) {
    if (i > 0 && (inteiro.length - i) % 3 == 0) buffer.write('.');
    buffer.write(inteiro[i]);
  }
  return '${negativo ? '-' : ''}R\$ ${buffer.toString()},${partes[1]}';
}

String _dois(int n) => n.toString().padLeft(2, '0');

/// DateTime -> "2026-10-28" (formato que a API espera).
String dataIso(DateTime d) => '${d.year.toString().padLeft(4, '0')}-${_dois(d.month)}-${_dois(d.day)}';

/// DateTime -> "28/10/2026"
String dataBr(DateTime d) => '${_dois(d.day)}/${_dois(d.month)}/${d.year}';

/// "2026-10-28" (ou null) -> DateTime sem hora.
DateTime? lerData(dynamic valor) {
  if (valor == null) return null;
  final d = DateTime.tryParse(valor.toString());
  if (d == null) return null;
  return DateTime(d.year, d.month, d.day);
}

/// "2026-10-28" -> "28/10/2026"; null/inválido -> "-".
String dataBrDeIso(dynamic valor) {
  final d = lerData(valor);
  return d == null ? '-' : dataBr(d);
}

/// Aceita "12,50", "1.234,50" e "12.50". Devolve null se não for número.
double? lerNumero(String texto) {
  var t = texto.trim();
  if (t.isEmpty) return null;
  if (t.contains(',')) {
    t = t.replaceAll('.', '').replaceAll(',', '.');
  }
  return double.tryParse(t);
}

/// Converte o que a API devolveu (int, double ou null) em double.
double numero(dynamic v) => (v as num?)?.toDouble() ?? 0.0;
