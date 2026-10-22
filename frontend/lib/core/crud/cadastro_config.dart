import 'package:flutter/material.dart';

enum TipoCampo { texto, inteiro }

/// Opção de um campo de seleção (dropdown) cujo valor enviado à API é um int.
class OpcaoCampo {
  final int valor;
  final String rotulo;
  const OpcaoCampo(this.valor, this.rotulo);
}

/// Descreve um campo do formulário. [chave] é o nome do campo no JSON
/// que a API espera (ex.: `nome_fantasia`).
class CampoCadastro {
  final String chave;
  final String rotulo;
  final TipoCampo tipo;
  final bool obrigatorio;
  final String valorInicial;
  final String? ajuda;
  final int? minimo;
  final List<OpcaoCampo>? opcoes;

  const CampoCadastro({
    required this.chave,
    required this.rotulo,
    this.tipo = TipoCampo.texto,
    this.obrigatorio = false,
    this.valorInicial = '',
    this.ajuda,
    this.minimo,
    this.opcoes,
  });
}

/// Descreve um cadastro simples (CRUD) de um domínio do backend.
/// A tela de lista e o formulário genéricos usam isto para se montar.
class CadastroConfig {
  final String titulo; // plural: "Categorias"
  final String singular; // "categoria"
  final bool feminino; // define "Nova" ou "Novo" no botão/título
  final String caminho; // rota da API: "/categorias"
  final IconData icone;
  final List<CampoCadastro> campos;
  final String Function(Map<String, dynamic> item) tituloDoItem;
  final String Function(Map<String, dynamic> item)? subtituloDoItem;

  const CadastroConfig({
    required this.titulo,
    required this.singular,
    required this.feminino,
    required this.caminho,
    required this.icone,
    required this.campos,
    required this.tituloDoItem,
    this.subtituloDoItem,
  });

  String get novo => feminino ? 'Nova $singular' : 'Novo $singular';
}
