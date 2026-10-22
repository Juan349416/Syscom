import 'package:flutter/material.dart';

import '../../core/crud/cadastro_config.dart';

/// Um [CadastroConfig] por domínio de cadastro simples do backend.
/// Para criar um novo cadastro, basta adicionar uma configuração aqui
/// e uma linha no menu da HomeScreen.

String _txt(Map<String, dynamic> m, String chave) => (m[chave] ?? '').toString();

final cadastroCategorias = CadastroConfig(
  titulo: 'Categorias',
  singular: 'categoria',
  feminino: true,
  caminho: '/categorias',
  icone: Icons.category_outlined,
  campos: const [
    CampoCadastro(chave: 'nome', rotulo: 'Nome', obrigatorio: true),
  ],
  tituloDoItem: (m) => _txt(m, 'nome'),
  subtituloDoItem: (m) => 'ID ${_txt(m, 'id')}',
);

final cadastroFornecedores = CadastroConfig(
  titulo: 'Fornecedores',
  singular: 'fornecedor',
  feminino: false,
  caminho: '/fornecedores',
  icone: Icons.local_shipping_outlined,
  campos: const [
    CampoCadastro(
        chave: 'nome_fantasia', rotulo: 'Nome fantasia', obrigatorio: true),
    CampoCadastro(chave: 'razao_social', rotulo: 'Razão social'),
    CampoCadastro(chave: 'cnpj', rotulo: 'CNPJ'),
  ],
  tituloDoItem: (m) => _txt(m, 'nome_fantasia'),
  subtituloDoItem: (m) {
    final partes = [_txt(m, 'razao_social'), _txt(m, 'cnpj')]
        .where((p) => p.isNotEmpty);
    return partes.join(' · ');
  },
);

final cadastroClientes = CadastroConfig(
  titulo: 'Clientes',
  singular: 'cliente',
  feminino: false,
  caminho: '/clientes',
  icone: Icons.people_outline,
  campos: const [
    CampoCadastro(chave: 'nome', rotulo: 'Nome', obrigatorio: true),
    CampoCadastro(chave: 'cpf', rotulo: 'CPF', obrigatorio: true),
    CampoCadastro(chave: 'rg', rotulo: 'RG'),
    CampoCadastro(chave: 'endereco', rotulo: 'Endereço'),
    CampoCadastro(chave: 'telefone', rotulo: 'Telefone'),
  ],
  tituloDoItem: (m) => _txt(m, 'nome'),
  subtituloDoItem: (m) {
    final partes = ['CPF ${_txt(m, 'cpf')}', _txt(m, 'telefone')]
        .where((p) => p.isNotEmpty);
    return partes.join(' · ');
  },
);

final cadastroFormasPagamento = CadastroConfig(
  titulo: 'Formas de pagamento',
  singular: 'forma de pagamento',
  feminino: true,
  caminho: '/formas-pagamento',
  icone: Icons.payments_outlined,
  campos: const [
    CampoCadastro(chave: 'nome', rotulo: 'Nome', obrigatorio: true),
    CampoCadastro(
      chave: 'qtde_parcela',
      rotulo: 'Quantidade de parcelas',
      tipo: TipoCampo.inteiro,
      valorInicial: '1',
      minimo: 1,
    ),
    CampoCadastro(
      chave: 'prazo',
      rotulo: 'Prazo (dias entre parcelas)',
      tipo: TipoCampo.inteiro,
      valorInicial: '0',
      minimo: 0,
    ),
    CampoCadastro(
      chave: 'avista_aprazo',
      rotulo: 'Tipo',
      valorInicial: '0',
      opcoes: [OpcaoCampo(0, 'À vista'), OpcaoCampo(1, 'A prazo')],
    ),
  ],
  tituloDoItem: (m) => _txt(m, 'nome'),
  subtituloDoItem: (m) =>
      '${m['avista_aprazo'] == 1 ? 'A prazo' : 'À vista'} · '
      '${_txt(m, 'qtde_parcela')}x · prazo ${_txt(m, 'prazo')} dias',
);

final cadastroTiposConta = CadastroConfig(
  titulo: 'Tipos de conta',
  singular: 'tipo de conta',
  feminino: false,
  caminho: '/tipos-conta',
  icone: Icons.account_balance_outlined,
  campos: const [
    CampoCadastro(chave: 'descricao', rotulo: 'Descrição', obrigatorio: true),
  ],
  tituloDoItem: (m) => _txt(m, 'descricao'),
  subtituloDoItem: (m) => 'ID ${_txt(m, 'id')}',
);
