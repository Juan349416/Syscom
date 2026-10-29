import 'crud/cadastro_config.dart';
import 'crud/cadastro_service.dart';

/// Carrega um cadastro simples e devolve `id -> nome`, para mostrar
/// "Fornecedor: Distribuidora X" em vez de "fornecedor 3" nas telas.
Future<Map<int, String>> carregarNomes(CadastroConfig config) async {
  final itens = await CadastroService(config).listar();
  return {for (final i in itens) i['id'] as int: config.tituloDoItem(i)};
}
