# -*- coding: utf-8 -*-
"""
app/dominios/relatorios/service.py

RF012 / RF013: relatorios de venda e compra, com filtros. Este dominio nao
tem entidade propria - combina os repositorios de vendas e compras.

Alem dos dois relatorios simples, oferece:
  - o relatorio CONSOLIDADO (Composite: uma arvore de relatorios);
  - a EXPORTACAO de qualquer relatorio (Adapter: CSV, JSON...).
"""

from __future__ import annotations

from datetime import date
from typing import Any, Dict, List, Optional, Tuple

from app.arquitetura.service_layer.service_base import ServiceBase
from app.dominios.compras.models import Compra
from app.dominios.vendas.models import Venda
from app.estruturais.adapter.exportadores import exportador_para
from app.estruturais.composite.relatorio import (
    COLUNAS, ComponenteDeRelatorio, FiltroDePeriodo, RelatorioDeCompras, RelatorioDeVendas,
    montar_relatorio_consolidado,
)
from app.nucleo.erros import RegraDeNegocioError


class RelatorioService(ServiceBase):

    def relatorio_vendas(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
                         cliente_id: Optional[int] = None) -> List[Venda]:
        return self.fabrica.vendas().listar(data_inicio, data_fim, cliente_id)

    def relatorio_compras(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
                          fornecedor_id: Optional[int] = None) -> List[Compra]:
        return self.fabrica.compras().listar(data_inicio, data_fim, fornecedor_id)

    # --- COMPOSITE ------------------------------------------------------
    def relatorio_consolidado(self, data_inicio: Optional[date] = None,
                              data_fim: Optional[date] = None) -> Dict[str, Any]:
        return self._montar("consolidado", FiltroDePeriodo(data_inicio, data_fim)).para_dict()

    def _montar(self, nome: str, filtro: FiltroDePeriodo) -> ComponenteDeRelatorio:
        if nome == "consolidado":
            return montar_relatorio_consolidado(self.fabrica, filtro)
        if nome == "vendas":
            return RelatorioDeVendas("Vendas", self.fabrica, filtro)
        if nome == "compras":
            return RelatorioDeCompras("Compras", self.fabrica, filtro)
        raise RegraDeNegocioError(f"Relatorio '{nome}' desconhecido (use: vendas, compras, consolidado).")

    # --- ADAPTER --------------------------------------------------------
    def exportar(self, nome: str, formato: str, data_inicio: Optional[date] = None,
                 data_fim: Optional[date] = None) -> Tuple[bytes, str, str]:
        """Devolve (conteudo, media_type, nome_do_arquivo)."""
        exportador = exportador_para(formato)
        relatorio = self._montar(nome, FiltroDePeriodo(data_inicio, data_fim))
        conteudo = exportador.exportar(relatorio.titulo, COLUNAS, relatorio.linhas())
        return conteudo, exportador.media_type, f"relatorio-{nome}.{exportador.extensao}"
