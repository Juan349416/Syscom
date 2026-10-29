import 'package:flutter/material.dart';

import '../cadastros/cadastros.dart';
import 'transacao_config.dart';

final transacaoCompra = TransacaoConfig(
  titulo: 'Compras',
  singular: 'compra',
  icone: Icons.shopping_cart_outlined,
  caminho: '/compras',
  caminhoRelatorio: '/relatorios/compras',
  parceiro: cadastroFornecedores,
  parceiroChave: 'fornecedor_id',
  dataChave: 'data_compra',
  controlaEstoque: false,
  valorSugerido: (p) => p.valorUltimaCompra,
);

final transacaoVenda = TransacaoConfig(
  titulo: 'Vendas',
  singular: 'venda',
  icone: Icons.point_of_sale_outlined,
  caminho: '/vendas',
  caminhoRelatorio: '/relatorios/vendas',
  parceiro: cadastroClientes,
  parceiroChave: 'cliente_id',
  dataChave: 'data_venda',
  controlaEstoque: true,
  valorSugerido: (p) => p.valorUltimaVenda,
);
