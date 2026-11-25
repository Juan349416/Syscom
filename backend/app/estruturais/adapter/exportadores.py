"""PADRAO ESTRUTURAL: Adapter (GoF) - exportar relatorios (RNF-P008).

O sistema quer UMA interface para exportar um relatorio:

    exportador.exportar(titulo, colunas, linhas) -> bytes

Mas as bibliotecas que sabem escrever cada formato tem interfaces
incompativeis entre si e com a nossa: o modulo `csv` quer `writer.writerow(lista)`
e o modulo `json` quer `json.dumps(obj)`. Cada ADAPTADOR embrulha uma delas
e a faz "falar" a interface do sistema:

    ExportadorDeRelatorio (Target)
        AdaptadorCsv   -> adapta csv.writer   (Adaptee)
        AdaptadorJson  -> adapta json.dumps   (Adaptee)

Para acrescentar PDF ou XLSX (o `JasperReports` da versao Java) e' escrever
mais um adaptador sobre a biblioteca escolhida; o service e o controller
nao mudam.
"""
from __future__ import annotations

import csv
import io
import json
from abc import ABC, abstractmethod
from typing import Any, Dict, Sequence

from app.nucleo.erros import RegraDeNegocioError

Linha = Dict[str, Any]


class ExportadorDeRelatorio(ABC):
    """Target: a interface que o sistema espera."""

    media_type: str
    extensao: str

    @abstractmethod
    def exportar(self, titulo: str, colunas: Sequence[str], linhas: Sequence[Linha]) -> bytes:
        ...


class AdaptadorCsv(ExportadorDeRelatorio):
    """Adapta `csv.writer`. Usa `;` e BOM UTF-8: e' o que o Excel em
    portugues espera para abrir sem desconfigurar acentos e colunas."""

    media_type = "text/csv; charset=utf-8"
    extensao = "csv"

    def exportar(self, titulo, colunas, linhas):
        saida = io.StringIO()
        escritor = csv.writer(saida, delimiter=";")        # o Adaptee
        escritor.writerow(colunas)                          # nossa interface -> a dele
        for linha in linhas:
            escritor.writerow([linha.get(coluna, "") for coluna in colunas])
        return ("﻿" + saida.getvalue()).encode("utf-8")


class AdaptadorJson(ExportadorDeRelatorio):
    """Adapta `json.dumps`."""

    media_type = "application/json"
    extensao = "json"

    def exportar(self, titulo, colunas, linhas):
        corpo = {"titulo": titulo,
                 "linhas": [{coluna: linha.get(coluna) for coluna in colunas} for linha in linhas]}
        return json.dumps(corpo, ensure_ascii=False, indent=2, default=str).encode("utf-8")


_EXPORTADORES = {"csv": AdaptadorCsv, "json": AdaptadorJson}


def exportador_para(formato: str) -> ExportadorDeRelatorio:
    try:
        return _EXPORTADORES[formato.lower()]()
    except KeyError:
        raise RegraDeNegocioError(
            f"Formato '{formato}' nao suportado (use: {', '.join(sorted(_EXPORTADORES))}).")
