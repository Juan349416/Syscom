import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/widgets/barra_pesquisa.dart';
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
  final _busca = TextEditingController();
  // null = ainda não pesquisou: a lista só carrega ao apertar "Pesquisar".
  Future<List<Usuario>>? _futuro;

  @override
  void dispose() {
    _busca.dispose();
    super.dispose();
  }

  Future<List<Usuario>> _buscar() async {
    final filtro = _busca.text;
    final todos = await _service.listar();
    return todos
        .where((u) => contemTexto(filtro, [u.nome, u.login, u.perfilRotulo]))
        .toList();
  }

  void _pesquisar() {
    setState(() {
      _futuro = _buscar();
    });
  }

  void _recarregar() {
    if (_futuro != null) _pesquisar();
  }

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
    if (!ehAdmin) {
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
      body: Column(
        children: [
          BarraPesquisa(
            controller: _busca,
            onPesquisar: _pesquisar,
            dica: 'Nome, login ou perfil (vazio lista tudo)',
          ),
          Expanded(child: _resultado()),
        ],
      ),
    );
  }

  Widget _resultado() {
    if (_futuro == null) {
      return const MensagemVazia('Use o botão Pesquisar para listar os usuários.',
          icone: Icons.search);
    }
    return RefreshIndicator(
        onRefresh: () async => _pesquisar(),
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
              return const MensagemVazia('Nenhum usuário encontrado.');
            }
            return ListView.separated(
              physics: const AlwaysScrollableScrollPhysics(),
              padding: const EdgeInsets.only(bottom: 88),
              itemCount: usuarios.length,
              separatorBuilder: (_, _) => const Divider(height: 1),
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
      );
  }
}
