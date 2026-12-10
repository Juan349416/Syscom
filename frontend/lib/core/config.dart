import 'package:flutter/foundation.dart';

/// Endereço do backend SisCom (FastAPI).
///
/// Escolhido automaticamente conforme a plataforma:
///   - Web / Desktop / iOS simulator -> http://127.0.0.1:8000
///   - Emulador Android              -> http://10.0.2.2:8000
///
/// Celular físico: troque por http://SEU_IP_NA_REDE_LOCAL:8000 e rode o
/// backend com `uvicorn app.main:app --host 0.0.0.0`.
class ApiConfig {
  static String get baseUrl {
    if (!kIsWeb && defaultTargetPlatform == TargetPlatform.android) {
      return 'http://10.0.2.2:8000';
    }
    return 'https://syscom.onrender.com';
  }
}
