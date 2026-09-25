class Produto {
  final int? id;
  final String nome;
  final int categoriaId;
  final int qtdeEstoque;
  final double? precoMedio;
  final double? valorUltimaCompra;
  final double? valorUltimaVenda;

  Produto({
    this.id,
    required this.nome,
    required this.categoriaId,
    this.qtdeEstoque = 0,
    this.precoMedio,
    this.valorUltimaCompra,
    this.valorUltimaVenda,
  });

  factory Produto.fromJson(Map<String, dynamic> json) => Produto(
        id: json['id'],
        nome: json['nome'],
        categoriaId: json['categoria_id'],
        qtdeEstoque: json['qtde_estoque'],
        precoMedio: (json['preco_medio'] as num?)?.toDouble(),
        valorUltimaCompra: (json['valor_ultima_compra'] as num?)?.toDouble(),
        valorUltimaVenda: (json['valor_ultima_venda'] as num?)?.toDouble(),
      );

  /// Só os campos que ProdutoEntrada (backend) aceita.
  Map<String, dynamic> toEntradaJson() => {
        'nome': nome,
        'categoria_id': categoriaId,
        'qtde_estoque': qtdeEstoque,
      };
}
