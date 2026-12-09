import '../api/api_client.dart';
import 'cadastro_config.dart';

/// Serviço HTTP genérico dos cadastros simples: o backend expõe
/// criar / listar / atualizar (PUT) / excluir, e o app segue esse contrato.
class CadastroService {
  final CadastroConfig config;
  final _api = ApiClient.instance;

  CadastroService(this.config);

  Future<List<Map<String, dynamic>>> listar() async {
    final resposta = await _api.get(config.caminho) as List;
    return resposta
        .map((item) => Map<String, dynamic>.from(item as Map))
        .toList();
  }

  Future<void> criar(Map<String, dynamic> corpo) async {
    await _api.post(config.caminho, corpo);
  }

  Future<void> atualizar(int id, Map<String, dynamic> corpo) async {
    await _api.put('${config.caminho}/$id', corpo);
  }

  Future<void> excluir(int id) => _api.delete('${config.caminho}/$id');
}
