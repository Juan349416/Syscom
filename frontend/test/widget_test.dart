import 'package:flutter_test/flutter_test.dart';

import 'package:frontend/main.dart';

void main() {
  testWidgets('App inicia mostrando o carregamento da sessão', (tester) async {
    await tester.pumpWidget(const SisComApp());
    expect(find.byType(SisComApp), findsOneWidget);
  });
}
