import csv
import io
from datetime import datetime

from flask import Blueprint, Response, render_template, request

from . import dados_demo as dados  # na integração: trocar pela camada real

bp = Blueprint("ui", __name__)

CABECALHO_CSV = ["ID", "Data/Hora", "Equipamento", "Origem", "Destino", "Responsável", "Observação"]


@bp.app_template_filter("datahora")
def datahora(valor):
    return valor.strftime("%d/%m/%Y %H:%M") if valor else "—"


def _data(texto):
    try:
        return datetime.strptime(texto, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None  # data inválida é ignorada, nunca gera erro 500


def _filtros():
    return {
        "q": request.args.get("q", "").strip() or None,
        "inicio": _data(request.args.get("inicio")),
        "fim": _data(request.args.get("fim")),
        "local": request.args.get("local", "").strip() or None,
    }


def _celula_segura(valor):
    """Evita injeção de fórmulas ao abrir o CSV no Excel."""
    texto = "" if valor is None else str(valor)
    return "'" + texto if texto[:1] in ("=", "+", "-", "@", "\t", "\r") else texto


@bp.route("/")
def painel():
    return render_template(
        "dashboard.html",
        resumo=dados.resumo(),
        recentes=dados.listar_transferencias()[:5],
    )


@bp.route("/transferencias")
def transferencias():
    return render_template(
        "transferencias.html",
        itens=dados.listar_transferencias(**_filtros()),
        locais=dados.listar_locais(),
        args=request.args,
    )


@bp.route("/transferencias/exportar.csv")
def exportar_csv():
    itens = dados.listar_transferencias(**_filtros())
    saida = io.StringIO()
    escritor = csv.writer(saida, delimiter=";")  # ';' é o padrão do Excel em pt-BR
    escritor.writerow(CABECALHO_CSV)
    for t in itens:
        escritor.writerow([
            t["id"],
            t["data"].strftime("%d/%m/%Y %H:%M"),
            _celula_segura(t["equipamento"]),
            _celula_segura(t["origem"]),
            _celula_segura(t["destino"]),
            _celula_segura(t["responsavel"]),
            _celula_segura(t["observacao"]),
        ])
    nome = f"transferencias_{datetime.now():%Y%m%d_%H%M}.csv"
    return Response(
        saida.getvalue().encode("utf-8-sig"),  # BOM: o Excel reconhece os acentos
        mimetype="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{nome}"'},
    )


@bp.app_errorhandler(404)
def nao_encontrado(_erro):
    return render_template("404.html"), 404
