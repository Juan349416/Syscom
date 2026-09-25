import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import '../config.dart';
import 'api_exception.dart';

/// Cliente HTTP único do app. Guarda o token de autenticação (via
/// SharedPreferences) e oferece get/post/postForm/delete já
/// convertendo JSON e traduzindo erros da API em [ApiException].
class ApiClient {
  ApiClient._();
  static final ApiClient instance = ApiClient._();

  static const _chaveToken = 'siscom_token';
  String? _token;

  Future<void> _carregarToken() async {
    if (_token != null) return;
    final prefs = await SharedPreferences.getInstance();
    _token = prefs.getString(_chaveToken);
  }

  Future<void> salvarToken(String token) async {
    _token = token;
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_chaveToken, token);
  }

  Future<void> limparToken() async {
    _token = null;
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(_chaveToken);
  }

  Future<bool> get temToken async {
    await _carregarToken();
    return _token != null;
  }

  Uri _uri(String caminho) => Uri.parse('${ApiConfig.baseUrl}$caminho');

  Future<Map<String, String>> _headers({bool comJson = true}) async {
    await _carregarToken();
    return {
      if (comJson) 'Content-Type': 'application/json',
      if (_token != null) 'Authorization': 'Bearer $_token',
    };
  }

  dynamic _decodificar(http.Response resposta) {
    if (resposta.statusCode >= 200 && resposta.statusCode < 300) {
      if (resposta.body.isEmpty) return null;
      return jsonDecode(utf8.decode(resposta.bodyBytes));
    }
    String detalhe = 'Erro ${resposta.statusCode}';
    try {
      final corpo = jsonDecode(utf8.decode(resposta.bodyBytes));
      if (corpo is Map && corpo['detail'] != null) {
        detalhe = corpo['detail'].toString();
      }
    } catch (_) {
      // corpo não é JSON — mantém a mensagem genérica
    }
    throw ApiException(detalhe, statusCode: resposta.statusCode);
  }

  Future<dynamic> get(String caminho) async {
    final resposta = await http.get(_uri(caminho), headers: await _headers());
    return _decodificar(resposta);
  }

  Future<dynamic> post(String caminho, Map<String, dynamic> corpo) async {
    final resposta = await http.post(
      _uri(caminho),
      headers: await _headers(),
      body: jsonEncode(corpo),
    );
    return _decodificar(resposta);
  }

  /// Usado só pelo login: o endpoint /auth/login espera
  /// application/x-www-form-urlencoded (OAuth2PasswordRequestForm),
  /// não JSON.
  Future<dynamic> postForm(String caminho, Map<String, String> campos) async {
    final resposta = await http.post(
      _uri(caminho),
      headers: const {'Content-Type': 'application/x-www-form-urlencoded'},
      body: campos,
    );
    return _decodificar(resposta);
  }

  Future<void> delete(String caminho) async {
    final resposta = await http.delete(_uri(caminho), headers: await _headers());
    _decodificar(resposta);
  }
}
