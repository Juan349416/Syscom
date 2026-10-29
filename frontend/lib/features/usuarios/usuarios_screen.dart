import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/widgets/estado_carga.dart';
import '../auth/auth_provider.dart';
import '../auth/auth_service.dart';
import 'usuario_form_screen.dart';
import 'usuario_service.dart';

/// Lista de usuários e botão de cadastro. Só o administrador chega aqui:
/// o menu esconde o item para os outros perfis, esta tela se recusa a
/// abrir sem perfil de admin e o backend responde 403 de qualquer forma.
class UsuariosScreen extends StatefulWidget {
  const UsuariosScreen({super.key});

  @override
  State<UsuariosScreen> createState() => _UsuariosScreenState();
}

class _UsuariosScreenState extends State<UsuariosScreen> {
  final _service = UsuarioService();
  Future<List<Usuario>>? _futuro;

  @override
  void initState() {
    super.initState();
    // só dispara a chamada se for admin (evita um 403 à toa)
    final ehAdmin = context.read<AuthProvider>().usuario?.isAdmin ?? false;
    if (ehAdmin) _futuro = _service.listar();
  }

  void _recarregar() => setState(() => _futuro = _service.listar());

  Future<void> _novo() async {
    final criado = await Navigator.of(context).push<Usuario>(
      MaterialPageRoute(builder: (_) => const UsuarioFormScreen()),
    );
    if (criado == null) return;
    _recarregar();
    if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Usuário "${criado.login}" cadastrado.')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final ehAdmin = context.watch<AuthProvider>().usuario?.isAdmin ?? false;
    if (!ehAdmin || _futuro == null) {
      return const Center(
        child: Padding(
          padding: EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(Icons.lock_outline, size: 48),
              SizedBox(height: 12),
              Text(
                'Acesso restrito: apenas administradores podem gerenciar usuários.',
                textAlign: TextAlign.center,
              ),
            ],
          ),
        ),
      );
    }

    return Scaffold(
      floatingActionButton: FloatingActionButton.extended(
        onPressed: _novo,
        icon: const Icon(Icons.person_add_alt_1_outlined),
        label: const Text('Novo usuário'),
      ),
      body: RefreshIndicator(
        onRefresh: () async => _recarregar(),
        child: FutureBuilder<List<Usuario>>(
          future: _futuro,
          builder: (context, snapshot) {
            if (snapshot.connectionState == ConnectionState.waiting) {
              return const Center(child: CircularProgressIndicator());
            }
            if (snapshot.hasError) {
              return MensagemVazia(mensagemDeErro(snapshot.error!),
                  icone: Icons.error_outline);
            }
            final usuarios = snapshot.data ?? [];
            if (usuarios.isEmpty) {
              return const MensagemVazia('Nenhum usuário cadastrado.');
            }
            return ListView.separated(
              physics: const AlwaysScrollableScrollPhysics(),
              padding: const EdgeInsets.only(bottom: 88),
              itemCount: usuarios.length,
              separatorBuilder: (_, __) => const Divider(height: 1),
              itemBuilder: (context, i) {
                final u = usuarios[i];
                return ListTile(
                  leading: Icon(u.isAdmin
                      ? Icons.admin_panel_settings_outlined
                      : Icons.person_outline),
                  title: Text(u.nome),
                  subtitle: Text('${u.login} · ${u.perfilRotulo}'),
                );
              },
            );
          },
        ),
      ),
    );
  }
}
