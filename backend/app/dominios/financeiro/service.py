# -*- coding: utf-8 -*-
"""app/dominios/financeiro/service.py - RF011 / RF014: baixa de parcela e relatorio de contas."""

from __future__ import annotations

from datetime import date
from typing import List, Optional

from app.arquitetura.service_layer.service_base import ServiceBase
from app.comportamentais.observer.eventos import PARCELA_BAIXADA
from app.dominios.financeiro.models import Financeiro, FinanceiroParcela
from app.nucleo.erros import NaoEncontradoError, RegraDeNegocioError


class FinanceiroService(ServiceBase):

    def dar_baixa_em_parcela(self, id_parcela: int, data_pagamento: Optional[date] = None) -> FinanceiroParcela:
        data_pagamento = data_pagamento or date.today()
        parcela = self.fabrica.parcelas().buscar_por_id(id_parcela)
        if parcela is None:
            raise NaoEncontradoError("Parcela nao encontrada.")
        if parcela.esta_paga():
            raise RegraDeNegocioError(f"A parcela {id_parcela} ja esta baixada.")

        with self.uow:
            parcela.dar_baixa(data_pagamento)  # regra no proprio objeto de dominio

        self._anunciar(PARCELA_BAIXADA, parcela_id=parcela.id, valor=parcela.valor_final)
        return parcela

    def relatorio_contas(self, data_inicio: Optional[date] = None, data_fim: Optional[date] = None,
                         pagar_ou_receber: Optional[int] = None) -> List[Financeiro]:
        return self.fabrica.financeiros().listar(data_inicio, data_fim, pagar_ou_receber)
