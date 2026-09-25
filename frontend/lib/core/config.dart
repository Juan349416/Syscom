/// Endereço do backend SisCom (FastAPI).
///
/// Ajuste conforme onde você for rodar o app:
///   - Emulador Android          -> http://10.0.2.2:8000
///   - iOS simulator / Desktop   -> http://127.0.0.1:8000
///   - Web (mesma máquina)       -> http://127.0.0.1:8000
///   - Celular físico            -> http://SEU_IP_NA_REDE_LOCAL:8000
class ApiConfig {
  static const String baseUrl = 'http://127.0.0.1:8000';
}
