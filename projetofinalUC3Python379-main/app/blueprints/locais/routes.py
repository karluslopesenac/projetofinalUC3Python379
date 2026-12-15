from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.utils import admin_required, login_required
from . import repository, services

bp = Blueprint("locais", __name__)


@bp.get("/")
@login_required
def index():
    busca = request.args.get("q", "").strip()
    locais = repository.listar(busca)
    return render_template("locais/index.html", locais=locais, busca=busca)


@bp.route("/novo", methods=["GET", "POST"])
@admin_required
def novo():
    if request.method == "POST":
        sucesso, mensagem = services.salvar_local(request.form)
        flash(mensagem, "success" if sucesso else "danger")
        if sucesso:
            return redirect(url_for("locais.index"))

    return render_template("locais/form.html", local=None)


@bp.route("/<int:local_id>/editar", methods=["GET", "POST"])
@admin_required
def editar(local_id):
    local = repository.buscar_por_id(local_id)
    if local is None:
        flash("Local não encontrado.", "danger")
        return redirect(url_for("locais.index"))

    if request.method == "POST":
        sucesso, mensagem = services.salvar_local(request.form, local_id)
        flash(mensagem, "success" if sucesso else "danger")
        if sucesso:
            return redirect(url_for("locais.index"))

    return render_template("locais/form.html", local=local)


@bp.post("/<int:local_id>/excluir")
@admin_required
def excluir(local_id):
    sucesso, mensagem = services.excluir_local(local_id)
    flash(mensagem, "success" if sucesso else "danger")
    return redirect(url_for("locais.index"))
