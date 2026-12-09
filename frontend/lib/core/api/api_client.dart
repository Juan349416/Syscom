import 'dart:async';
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
        detalhe = _formatarDetalhe(corpo['detail']);
      }
    } catch (_) {
      // corpo não é JSON — mantém a mensagem genérica
    }
    throw ApiException(detalhe, statusCode: resposta.statusCode);
  }

  /// O FastAPI devolve erros de validação (422) como uma lista de objetos
  /// {loc, msg, type}; aqui viram um texto legível ("nome: Field required").
  String _formatarDetalhe(dynamic detalhe) {
    if (detalhe is List) {
      return detalhe.map((e) {
        if (e is Map) {
          final loc = e['loc'] is List
              ? (e['loc'] as List).where((p) => p != 'body').join('.')
              : '';
          final msg = e['msg']?.toString() ?? e.toString();
          return loc.isEmpty ? msg : '$loc: $msg';
        }
        return e.toString();
      }).join('\n');
    }
    return detalhe.toString();
  }

  /// Executa a requisição e converte falhas de rede (backend desligado,
  /// CORS bloqueado, timeout) em uma [ApiException] com mensagem clara.
  Future<dynamic> _enviar(Future<http.Response> Function() requisicao) async {
    final http.Response resposta;
    try {
      resposta = await requisicao().timeout(const Duration(seconds: 15));
    } on TimeoutException {
      throw ApiException(
          'O servidor não respondeu a tempo (${ApiConfig.baseUrl}).');
    } on http.ClientException catch (e) {
      throw ApiException(
          'Não foi possível conectar ao backend em ${ApiConfig.baseUrl}. '
          'Verifique se ele está rodando e se o CORS está liberado. ($e)');
    }
    return _decodificar(resposta);
  }

  Future<dynamic> get(String caminho) => _enviar(() async {
        final headers = await _headers();
        return http.get(_uri(caminho), headers: headers);
      });

  Future<dynamic> post(String caminho, Map<String, dynamic> corpo) =>
      _enviar(() async {
        final headers = await _headers();
        return http.post(_uri(caminho),
            headers: headers, body: jsonEncode(corpo));
      });

  Future<dynamic> put(String caminho, Map<String, dynamic> corpo) =>
      _enviar(() async {
        final headers = await _headers();
        return http.put(_uri(caminho),
            headers: headers, body: jsonEncode(corpo));
      });

  /// Usado só pelo login: o endpoint /auth/login espera
  /// application/x-www-form-urlencoded (OAuth2PasswordRequestForm),
  /// não JSON.
  Future<dynamic> postForm(String caminho, Map<String, String> campos) =>
      _enviar(() => http.post(
            _uri(caminho),
            headers: const {
              'Content-Type': 'application/x-www-form-urlencoded'
            },
            body: campos,
          ));

  Future<void> delete(String caminho) => _enviar(() async {
        final headers = await _headers();
        return http.delete(_uri(caminho), headers: headers);
      });
}
