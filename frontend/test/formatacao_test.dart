import 'package:flutter_test/flutter_test.dart';

import 'package:frontend/core/formatacao.dart';

void main() {
  test('moeda formata em reais com separador de milhar', () {
    expect(moeda(1234.5), 'R\$ 1.234,50');
    expect(moeda(0), 'R\$ 0,00');
    expect(moeda(1000000), 'R\$ 1.000.000,00');
    expect(moeda(-5), '-R\$ 5,00');
    expect(moeda(null), '-');
  });

  test('lerNumero aceita vírgula e ponto', () {
    expect(lerNumero('12,50'), 12.5);
    expect(lerNumero('1.234,50'), 1234.5);
    expect(lerNumero('12.5'), 12.5);
    expect(lerNumero(''), isNull);
    expect(lerNumero('abc'), isNull);
  });

  test('datas', () {
    expect(dataIso(DateTime(2026, 10, 8)), '2026-10-08');
    expect(dataBr(DateTime(2026, 10, 8)), '08/10/2026');
    expect(dataBrDeIso('2026-10-28'), '28/10/2026');
    expect(dataBrDeIso(null), '-');
    expect(lerData('2026-10-28'), DateTime(2026, 10, 28));
  });
}
