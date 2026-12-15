"""Painel, transferências e exportação CSV."""
import csv
import io
from datetime import datetime
from flask import Blueprint, Response, abort, flash, redirect, render_template, request, session, url_for
from app.db import get_db, transacao
from app.utils import admin_required, login_required
from . import dados_demo as dados

bp = Blueprint("ui", __name__)
CABECALHO_CSV = ["ID", "Data/Hora", "Equipamento", "Origem", "Destino", "Responsável", "Observação"]


@bp.app_template_filter("datahora")
def datahora(valor):
    return valor.strftime("%d/%m/%Y %H:%M") if valor else "—"


def _data(texto):
    try:
        return datetime.strptime(texto, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def _filtros():
    return {"q": request.args.get("q", "").strip() or None,
            "inicio": _data(request.args.get("inicio")),
            "fim": _data(request.args.get("fim")),
            "local": request.args.get("local", "").strip() or None}


def _celula_segura(valor):
    texto = "" if valor is None else str(valor)
    return "'" + texto if texto[:1] in ("=", "+", "-", "@", "\t", "\r") else texto


@bp.route("/")
@login_required
def painel():
    return render_template("dashboard.html", resumo=dados.resumo(),
                           recentes=dados.listar_transferencias()[:5])


@bp.route("/configuracoes")
@login_required
def configuracoes():
    return render_template("configuracoes.html")


@bp.route("/transferencias")
@login_required
def transferencias():
    return render_template("transferencias.html",
                           itens=dados.listar_transferencias(**_filtros()),
                           locais=dados.listar_locais(), args=request.args,
                           equipamentos=get_db().execute(
                               "SELECT id,codigo,nome,local_id FROM equipamentos WHERE estado <> 'Baixado' ORDER BY nome"
                           ).fetchall(),
                           locais_rows=get_db().execute("SELECT id,nome FROM locais ORDER BY nome").fetchall())


@bp.post("/transferencias/nova")
@admin_required
def nova_transferencia():
    equipamento_id = request.form.get("equipamento_id", type=int)
    destino_id = request.form.get("destino_id", type=int)
    observacao = request.form.get("observacao", "").strip()
    equipamento = get_db().execute(
        "SELECT id, local_id FROM equipamentos WHERE id=? AND estado <> 'Baixado'", (equipamento_id,)
    ).fetchone() if equipamento_id else None
    destino = get_db().execute("SELECT id FROM locais WHERE id=?", (destino_id,)).fetchone() if destino_id else None
    if not equipamento or not destino:
        flash("Selecione um equipamento e um local de destino válidos.", "danger")
        return redirect(url_for("ui.transferencias"))
    if equipamento["local_id"] == destino_id:
        flash("O equipamento já está cadastrado nesse local.", "warning")
        return redirect(url_for("ui.transferencias"))
    try:
        with transacao() as db:
            db.execute("""INSERT INTO transferencias
                (equipamento_id, local_origem_id, local_destino_id, usuario_id, observacao)
                VALUES (?, ?, ?, ?, ?)""",
                (equipamento_id, equipamento["local_id"], destino_id, session["usuario_id"], observacao))
            db.execute("UPDATE equipamentos SET local_id=?, atualizado_em=CURRENT_TIMESTAMP WHERE id=?",
                       (destino_id, equipamento_id))
        flash("Transferência registrada com sucesso.", "success")
    except Exception:
        flash("Não foi possível registrar a transferência. Verifique os dados.", "danger")
    return redirect(url_for("ui.transferencias"))


@bp.route("/transferencias/exportar.csv")
@login_required
def exportar_csv():
    itens = dados.listar_transferencias(**_filtros())
    saida = io.StringIO()
    escritor = csv.writer(saida, delimiter=";")
    escritor.writerow(CABECALHO_CSV)
    for t in itens:
        escritor.writerow([t["id"], t["data"].strftime("%d/%m/%Y %H:%M"),
                           _celula_segura(t["equipamento"]), _celula_segura(t["origem"]),
                           _celula_segura(t["destino"]), _celula_segura(t["responsavel"]),
                           _celula_segura(t["observacao"])])
    nome = f"transferencias_{datetime.now():%Y%m%d_%H%M}.csv"
    return Response(saida.getvalue().encode("utf-8-sig"), mimetype="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="{nome}"'})


@bp.app_errorhandler(404)
def nao_encontrado(_erro):
    return render_template("404.html"), 404
