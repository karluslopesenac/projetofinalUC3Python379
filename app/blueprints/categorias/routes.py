from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.utils import admin_required, login_required
from . import repository, services

bp = Blueprint("categorias", __name__)


@bp.get("/")
@login_required
def index():
    busca = request.args.get("q", "").strip()
    categorias = repository.listar(busca)
    return render_template(
        "categorias/index.html",
        categorias=categorias,
        busca=busca
    )


@bp.route("/nova", methods=["GET", "POST"])
@admin_required
def nova():
    if request.method == "POST":
        sucesso, mensagem = services.salvar_categoria(
            request.form.get("nome"),
            request.form.get("descricao")
        )
        flash(mensagem, "success" if sucesso else "danger")
        if sucesso:
            return redirect(url_for("categorias.index"))

    return render_template("categorias/form.html", categoria=None)


@bp.route("/<int:categoria_id>/editar", methods=["GET", "POST"])
@admin_required
def editar(categoria_id):
    categoria = repository.buscar_por_id(categoria_id)
    if categoria is None:
        flash("Categoria não encontrada.", "danger")
        return redirect(url_for("categorias.index"))

    if request.method == "POST":
        sucesso, mensagem = services.salvar_categoria(
            request.form.get("nome"),
            request.form.get("descricao"),
            categoria_id
        )
        flash(mensagem, "success" if sucesso else "danger")
        if sucesso:
            return redirect(url_for("categorias.index"))

    return render_template("categorias/form.html", categoria=categoria)


@bp.post("/<int:categoria_id>/excluir")
@admin_required
def excluir(categoria_id):
    sucesso, mensagem = services.excluir_categoria(categoria_id)
    flash(mensagem, "success" if sucesso else "danger")
    return redirect(url_for("categorias.index"))
