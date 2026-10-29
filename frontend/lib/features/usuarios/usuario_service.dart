import '../../core/api/api_client.dart';
import '../auth/auth_service.dart';

/// Gestão de usuários. As duas rotas exigem perfil ADMIN no backend
/// (403 para os demais), então a restrição não depende só do app.
class UsuarioService {
  final _api = ApiClient.instance;

  Future<List<Usuario>> listar() async {
    final resposta = await _api.get('/auth/usuarios') as List;
    return resposta
        .map((item) => Usuario.fromJson(Map<String, dynamic>.from(item as Map)))
        .toList();
  }

  Future<Usuario> criar({
    required String nome,
    required String login,
    required String senha,
    required String perfil,
  }) async {
    final resposta = await _api.post('/auth/usuarios', {
      'nome': nome,
      'login': login,
      'senha': senha,
      'perfil': perfil,
    });
    return Usuario.fromJson(Map<String, dynamic>.from(resposta as Map));
  }
}
