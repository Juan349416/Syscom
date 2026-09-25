import 'package:flutter/foundation.dart';

import 'auth_service.dart';

enum StatusAuth { carregando, logado, deslogado }

/// Estado global de sessão. O `main.dart` decide qual tela mostrar
/// (login ou home) observando `status`.
class AuthProvider extends ChangeNotifier {
  final _service = AuthService();

  StatusAuth status = StatusAuth.carregando;
  Usuario? usuario;
  String? erro;

  AuthProvider() {
    _verificarSessao();
  }

  Future<void> _verificarSessao() async {
    if (await _service.estaLogado) {
      try {
        usuario = await _service.quemSouEu();
        status = StatusAuth.logado;
      } catch (_) {
        // token salvo mas inválido/expirado — volta pro login
        await _service.logout();
        status = StatusAuth.deslogado;
      }
    } else {
      status = StatusAuth.deslogado;
    }
    notifyListeners();
  }

  Future<bool> login(String login, String senha) async {
    erro = null;
    try {
      await _service.login(login, senha);
      usuario = await _service.quemSouEu();
      status = StatusAuth.logado;
      notifyListeners();
      return true;
    } catch (e) {
      erro = e.toString();
      notifyListeners();
      return false;
    }
  }

  Future<void> logout() async {
    await _service.logout();
    usuario = null;
    status = StatusAuth.deslogado;
    notifyListeners();
  }
}
