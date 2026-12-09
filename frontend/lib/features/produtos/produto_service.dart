import '../../core/api/api_client.dart';
import 'produto.dart';

/// O backend expõe criar/listar/buscar/atualizar (PUT)/excluir para Produto.
class ProdutoService {
  final _api = ApiClient.instance;

  Future<List<Produto>> listar() async {
    final resposta = await _api.get('/produtos') as List;
    return resposta
        .map((item) => Produto.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<Produto> criar(Produto produto) async {
    final resposta = await _api.post('/produtos', produto.toEntradaJson());
    return Produto.fromJson(resposta);
  }

  Future<Produto> atualizar(int id, Produto produto) async {
    final resposta = await _api.put('/produtos/$id', produto.toEntradaJson());
    return Produto.fromJson(resposta);
  }

  Future<void> excluir(int id) => _api.delete('/produtos/$id');
}
