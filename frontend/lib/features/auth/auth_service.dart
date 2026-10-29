import '../../core/api/api_client.dart';

class Usuario {
  final int id;
  final String nome;
  final String login;
  final String perfil;

  Usuario({
    required this.id,
    required this.nome,
    required this.login,
    required this.perfil,
  });

  factory Usuario.fromJson(Map<String, dynamic> json) => Usuario(
        id: json['id'],
        nome: json['nome'],
        login: json['login'],
        perfil: json['perfil'],
      );

  /// O backend grava o perfil como "ADMIN" ou "FUNCIONARIO".
  bool get isAdmin => perfil == 'ADMIN';

  String get perfilRotulo => isAdmin ? 'Administrador' : 'Funcionário';
}

class AuthService {
  final _api = ApiClient.instance;

  Future<void> login(String login, String senha) async {
    final resposta = await _api.postForm('/auth/login', {
      'username': login,
      'password': senha,
    });
    await _api.salvarToken(resposta['access_token']);
  }

  Future<Usuario> quemSouEu() async {
    final resposta = await _api.get('/auth/eu');
    return Usuario.fromJson(resposta);
  }

  Future<void> logout() => _api.limparToken();

  Future<bool> get estaLogado => _api.temToken;
}
