import '../../core/api/api_client.dart';
import 'transacao_config.dart';

/// Registra uma compra/venda (POST) e lê o histórico pelo endpoint de
/// relatórios (o backend não tem um GET de listagem em /compras e /vendas).
class TransacaoService {
  final TransacaoConfig config;
  final _api = ApiClient.instance;

  TransacaoService(this.config);

  /// Mais recentes primeiro.
  Future<List<Map<String, dynamic>>> historico() async {
    final resposta = await _api.get(config.caminhoRelatorio) as List;
    final lista = resposta
        .map((item) => Map<String, dynamic>.from(item as Map))
        .toList();
    lista.sort((a, b) {
      final porData = (b[config.dataChave] ?? '')
          .toString()
          .compareTo((a[config.dataChave] ?? '').toString());
      return porData != 0 ? porData : (b['id'] as int).compareTo(a['id'] as int);
    });
    return lista;
  }

  Future<Map<String, dynamic>> registrar(Map<String, dynamic> corpo) async {
    final resposta = await _api.post(config.caminho, corpo);
    return Map<String, dynamic>.from(resposta as Map);
  }
}
