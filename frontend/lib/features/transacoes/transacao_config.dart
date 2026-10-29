import 'package:flutter/material.dart';

import '../../core/crud/cadastro_config.dart';
import '../produtos/produto.dart';

/// Descreve uma operação comercial (compra ou venda). As telas de lista e de
/// formulário são as mesmas para as duas; só mudam os textos, as rotas da API
/// e quem é o "parceiro" (fornecedor na compra, cliente na venda).
class TransacaoConfig {
  final String titulo; // plural: "Compras"
  final String singular; // "compra"
  final IconData icone;
  final String caminho; // POST: "/compras"
  final String caminhoRelatorio; // GET: "/relatorios/compras"
  final CadastroConfig parceiro; // fornecedores (compra) ou clientes (venda)
  final String parceiroChave; // "fornecedor_id" / "cliente_id"
  final String dataChave; // "data_compra" / "data_venda"
  final bool controlaEstoque; // venda não pode passar do estoque (RNF-P003)
  final double? Function(Produto produto) valorSugerido;

  const TransacaoConfig({
    required this.titulo,
    required this.singular,
    required this.icone,
    required this.caminho,
    required this.caminhoRelatorio,
    required this.parceiro,
    required this.parceiroChave,
    required this.dataChave,
    required this.controlaEstoque,
    required this.valorSugerido,
  });

  String get nova => 'Nova $singular';
  String get parceiroRotulo => parceiro.singular[0].toUpperCase() + parceiro.singular.substring(1);
}
