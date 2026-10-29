import '../../core/api/api_client.dart';
import '../../core/formatacao.dart';

/// Contas a pagar/receber (RF014) e baixa de parcela (RF011).
class FinanceiroService {
  final _api = ApiClient.instance;

  /// [pagarOuReceber]: 0 = a pagar, 1 = a receber, null = todas.
  Future<List<Map<String, dynamic>>> contas({
    DateTime? inicio,
    DateTime? fim,
    int? pagarOuReceber,
  }) async {
    final filtros = <String, String>{
      if (inicio != null) 'data_inicio': dataIso(inicio),
      if (fim != null) 'data_fim': dataIso(fim),
      if (pagarOuReceber != null) 'pagar_ou_receber': '$pagarOuReceber',
    };
    final caminho = filtros.isEmpty
        ? '/financeiro/contas'
        : '/financeiro/contas?${Uri(queryParameters: filtros).query}';
    final resposta = await _api.get(caminho) as List;
    final lista = resposta
        .map((item) => Map<String, dynamic>.from(item as Map))
        .toList();
    // mais recentes primeiro
    lista.sort((a, b) {
      final porData =
          (b['data_conta'] ?? '').toString().compareTo((a['data_conta'] ?? '').toString());
      return porData != 0 ? porData : (b['id'] as int).compareTo(a['id'] as int);
    });
    return lista;
  }

  Future<void> darBaixa(int parcelaId, DateTime dataPagamento) async {
    await _api.post(
      '/financeiro/parcelas/$parcelaId/baixa',
      {'data_pagamento': dataIso(dataPagamento)},
    );
  }
}
