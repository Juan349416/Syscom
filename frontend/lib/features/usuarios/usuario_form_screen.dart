import 'package:flutter/material.dart';

import '../../core/api/api_exception.dart';
import 'usuario_service.dart';

/// Formulário de novo usuário. Devolve o [Usuario] criado ao fechar.
class UsuarioFormScreen extends StatefulWidget {
  const UsuarioFormScreen({super.key});

  @override
  State<UsuarioFormScreen> createState() => _UsuarioFormScreenState();
}

class _UsuarioFormScreenState extends State<UsuarioFormScreen> {
  final _formKey = GlobalKey<FormState>();
  final _service = UsuarioService();

  final _nomeCtrl = TextEditingController();
  final _loginCtrl = TextEditingController();
  final _senhaCtrl = TextEditingController();
  final _confirmaCtrl = TextEditingController();
  String _perfil = 'FUNCIONARIO';
  bool _mostrarSenha = false;

  bool _salvando = false;
  String? _erro;

  @override
  void dispose() {
    _nomeCtrl.dispose();
    _loginCtrl.dispose();
    _senhaCtrl.dispose();
    _confirmaCtrl.dispose();
    super.dispose();
  }

  Future<void> _salvar() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() {
      _salvando = true;
      _erro = null;
    });
    try {
      final criado = await _service.criar(
        nome: _nomeCtrl.text.trim(),
        login: _loginCtrl.text.trim(),
        senha: _senhaCtrl.text,
        perfil: _perfil,
      );
      if (mounted) Navigator.of(context).pop(criado);
    } on ApiException catch (e) {
      if (mounted) setState(() => _erro = e.message);
    } catch (e) {
      if (mounted) setState(() => _erro = 'Não foi possível salvar: $e');
    } finally {
      if (mounted) setState(() => _salvando = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Novo usuário')),
      body: Form(
        key: _formKey,
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            TextFormField(
              controller: _nomeCtrl,
              decoration: const InputDecoration(labelText: 'Nome completo *'),
              textCapitalization: TextCapitalization.words,
              validator: (v) =>
                  (v ?? '').trim().length < 2 ? 'Informe o nome (mínimo 2 letras)' : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _loginCtrl,
              decoration: const InputDecoration(
                labelText: 'Login *',
                helperText: 'Usado para entrar no sistema',
              ),
              autocorrect: false,
              validator: (v) {
                final login = (v ?? '').trim();
                if (login.length < 3) return 'Mínimo de 3 caracteres';
                if (login.contains(' ')) return 'Não use espaços';
                return null;
              },
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _senhaCtrl,
              obscureText: !_mostrarSenha,
              decoration: InputDecoration(
                labelText: 'Senha *',
                helperText: 'Mínimo de 6 caracteres',
                suffixIcon: IconButton(
                  icon: Icon(_mostrarSenha ? Icons.visibility_off : Icons.visibility),
                  tooltip: _mostrarSenha ? 'Ocultar senha' : 'Mostrar senha',
                  onPressed: () => setState(() => _mostrarSenha = !_mostrarSenha),
                ),
              ),
              validator: (v) => (v ?? '').length < 6 ? 'Mínimo de 6 caracteres' : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _confirmaCtrl,
              obscureText: !_mostrarSenha,
              decoration: const InputDecoration(labelText: 'Confirmar senha *'),
              validator: (v) => v != _senhaCtrl.text ? 'As senhas não conferem' : null,
            ),
            const SizedBox(height: 12),
            DropdownButtonFormField<String>(
              initialValue: _perfil,
              decoration: const InputDecoration(
                labelText: 'Perfil *',
                helperText: 'Administradores também podem cadastrar usuários',
              ),
              items: const [
                DropdownMenuItem(value: 'FUNCIONARIO', child: Text('Funcionário')),
                DropdownMenuItem(value: 'ADMIN', child: Text('Administrador')),
              ],
              onChanged: (v) => setState(() => _perfil = v ?? 'FUNCIONARIO'),
            ),
            if (_erro != null) ...[
              const SizedBox(height: 12),
              Text(_erro!, style: TextStyle(color: Theme.of(context).colorScheme.error)),
            ],
            const SizedBox(height: 20),
            FilledButton(
              onPressed: _salvando ? null : _salvar,
              child: _salvando
                  ? const SizedBox(
                      height: 18,
                      width: 18,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : const Text('Cadastrar usuário'),
            ),
          ],
        ),
      ),
    );
  }
}
