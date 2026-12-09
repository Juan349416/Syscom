import 'package:flutter/material.dart';

import '../api/api_exception.dart';
import 'cadastro_config.dart';
import 'cadastro_service.dart';

/// Formulário genérico de criação e edição, montado a partir de
/// [CadastroConfig.campos]. Se [item] for informado, edita esse registro (PUT).
class CadastroFormScreen extends StatefulWidget {
  final CadastroConfig config;
  final Map<String, dynamic>? item;

  const CadastroFormScreen({super.key, required this.config, this.item});

  @override
  State<CadastroFormScreen> createState() => _CadastroFormScreenState();
}

class _CadastroFormScreenState extends State<CadastroFormScreen> {
  final _formKey = GlobalKey<FormState>();
  late final CadastroService _service;

  // um controller por campo de texto/número; um valor por dropdown
  final Map<String, TextEditingController> _controllers = {};
  final Map<String, int?> _selecionados = {};

  bool _salvando = false;
  String? _erro;

  @override
  void initState() {
    super.initState();
    _service = CadastroService(widget.config);
    final item = widget.item;
    for (final campo in widget.config.campos) {
      final inicial = item?[campo.chave]?.toString() ?? campo.valorInicial;
      if (campo.opcoes != null) {
        _selecionados[campo.chave] = int.tryParse(inicial);
      } else {
        _controllers[campo.chave] = TextEditingController(text: inicial);
      }
    }
  }

  @override
  void dispose() {
    for (final c in _controllers.values) {
      c.dispose();
    }
    super.dispose();
  }

  Map<String, dynamic> _montarCorpo() {
    final corpo = <String, dynamic>{};
    for (final campo in widget.config.campos) {
      if (campo.opcoes != null) {
        corpo[campo.chave] = _selecionados[campo.chave];
      } else {
        final texto = _controllers[campo.chave]!.text.trim();
        corpo[campo.chave] =
            campo.tipo == TipoCampo.inteiro ? int.parse(texto) : texto;
      }
    }
    return corpo;
  }

  Future<void> _salvar() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() {
      _salvando = true;
      _erro = null;
    });
    try {
      final corpo = _montarCorpo();
      final item = widget.item;
      if (item == null) {
        await _service.criar(corpo);
      } else {
        await _service.atualizar(item['id'] as int, corpo);
      }
      if (mounted) Navigator.of(context).pop(true);
    } on ApiException catch (e) {
      setState(() => _erro = e.message);
    } catch (e) {
      setState(() => _erro = 'Não foi possível salvar: $e');
    } finally {
      if (mounted) setState(() => _salvando = false);
    }
  }

  Widget _construirCampo(CampoCadastro campo) {
    final rotulo = campo.obrigatorio ? '${campo.rotulo} *' : campo.rotulo;

    if (campo.opcoes != null) {
      return DropdownButtonFormField<int>(
        initialValue: _selecionados[campo.chave],
        decoration: InputDecoration(labelText: rotulo, helperText: campo.ajuda),
        items: [
          for (final o in campo.opcoes!)
            DropdownMenuItem<int>(value: o.valor, child: Text(o.rotulo)),
        ],
        onChanged: (v) => setState(() => _selecionados[campo.chave] = v),
        validator: (v) => v == null ? 'Selecione uma opção' : null,
      );
    }

    final numerico = campo.tipo == TipoCampo.inteiro;
    return TextFormField(
      controller: _controllers[campo.chave],
      decoration: InputDecoration(labelText: rotulo, helperText: campo.ajuda),
      keyboardType: numerico ? TextInputType.number : TextInputType.text,
      validator: (v) {
        final texto = (v ?? '').trim();
        if (texto.isEmpty) {
          return campo.obrigatorio || numerico ? 'Campo obrigatório' : null;
        }
        if (numerico) {
          final n = int.tryParse(texto);
          if (n == null) return 'Informe um número inteiro';
          if (campo.minimo != null && n < campo.minimo!) {
            return 'Mínimo: ${campo.minimo}';
          }
        }
        return null;
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final config = widget.config;
    return Scaffold(
      appBar: AppBar(
        title: Text(widget.item == null
            ? config.novo
            : 'Editar ${config.singular}'),
      ),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Form(
          key: _formKey,
          child: ListView(
            children: [
              for (final campo in config.campos) ...[
                _construirCampo(campo),
                const SizedBox(height: 12),
              ],
              if (_erro != null) ...[
                const SizedBox(height: 4),
                Text(
                  _erro!,
                  style: TextStyle(color: Theme.of(context).colorScheme.error),
                ),
              ],
              const SizedBox(height: 16),
              FilledButton(
                onPressed: _salvando ? null : _salvar,
                child: _salvando
                    ? const SizedBox(
                        height: 18,
                        width: 18,
                        child: CircularProgressIndicator(strokeWidth: 2),
                      )
                    : const Text('Salvar'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
