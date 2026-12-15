"""Rotas HTTP do módulo de equipamentos.

Recebem o pedido, chamam o serviço e devolvem a página. Não têm SQL
nem regra de negócio.
"""
from urllib.parse import urlencode

from flask import (Blueprint, abort, flash, redirect, render_template,
                   request, url_for)

from app.security import perfil_requerido
from app.utils import login_required
from . import repository as repo
from . import service
from .service import ESTADOS, ErroDeServico

bp = Blueprint("equipamentos", __name__, url_prefix="/equipamentos")


def _contexto_formulario():
    """Dados comuns aos selects do formulário."""
    return {
        "categorias": repo.listar_categorias(),
        "locais": repo.listar_locais(),
        "estados": ESTADOS,
    }


@bp.get("/")
@login_required
def lista():
    filtros = {
        "busca": request.args.get("q", "", type=str),
        "categoria_id": request.args.get("categoria_id", type=int),
        "local_id": request.args.get("local_id", type=int),
        "estado": request.args.get("estado", ""),
        "ordem": request.args.get("ordem", "codigo"),
    }
    pagina = request.args.get("pagina", 1, type=int)

    resultado = service.listar(
        busca=filtros["busca"],
        categoria_id=filtros["categoria_id"],
        local_id=filtros["local_id"],
        estado=filtros["estado"],
        ordem=filtros["ordem"],
        pagina=pagina,
    )

    # Mantém os filtros ao trocar de página
    query = urlencode({k: v for k, v in filtros.items() if v not in (None, "")})

    return render_template(
        "equipamentos/lista.html",
        resultado=resultado,
        filtros=filtros,
        query=query,
        **_contexto_formulario(),
    )


@bp.get("/<int:equipamento_id>")
@login_required
def ficha(equipamento_id):
    equipamento = repo.buscar_por_id(equipamento_id)
    if equipamento is None:
        abort(404)
    return render_template("equipamentos/ficha.html", e=equipamento)


@bp.route("/novo", methods=["GET", "POST"])
@perfil_requerido("administrador")
def novo():
    if request.method == "POST":
        try:
            codigo = service.cadastrar(service.ler_formulario(request.form))
            flash(f"Equipamento {codigo} cadastrado.", "success")
            return redirect(url_for("equipamentos.lista"))
        except ErroDeServico as erro:
            flash(str(erro), "danger")
            return render_template(
                "equipamentos/form.html",
                e=request.form,
                codigo=None,
                titulo="Novo equipamento",
                acao=url_for("equipamentos.novo"),
                **_contexto_formulario(),
            )

    return render_template(
        "equipamentos/form.html",
        e=None,
        codigo=None,
        titulo="Novo equipamento",
        acao=url_for("equipamentos.novo"),
        **_contexto_formulario(),
    )


@bp.route("/<int:equipamento_id>/editar", methods=["GET", "POST"])
@perfil_requerido("administrador")
def editar(equipamento_id):
    existente = repo.buscar_por_id(equipamento_id)
    if existente is None:
        abort(404)

    acao = url_for("equipamentos.editar", equipamento_id=equipamento_id)

    if request.method == "POST":
        try:
            service.editar(equipamento_id, service.ler_formulario(request.form))
            flash("Equipamento atualizado.", "success")
            return redirect(url_for("equipamentos.ficha", equipamento_id=equipamento_id))
        except ErroDeServico as erro:
            flash(str(erro), "danger")
            return render_template(
                "equipamentos/form.html",
                e=request.form,
                codigo=existente["codigo"],
                titulo="Editar equipamento",
                acao=acao,
                **_contexto_formulario(),
            )

    return render_template(
        "equipamentos/form.html",
        e=existente,
        codigo=existente["codigo"],
        titulo="Editar equipamento",
        acao=acao,
        **_contexto_formulario(),
    )


@bp.post("/<int:equipamento_id>/excluir")
@perfil_requerido("administrador")
def excluir(equipamento_id):
    try:
        service.excluir(equipamento_id)
        flash("Equipamento excluído.", "success")
    except ErroDeServico as erro:
        flash(str(erro), "danger")
    return redirect(url_for("equipamentos.lista"))
