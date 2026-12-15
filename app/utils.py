"""Decoradores de autenticação e autorização compartilhados."""
from functools import wraps
from flask import flash, redirect, session, url_for
from app.db import get_db


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        usuario_id = session.get("usuario_id")
        usuario = None
        if usuario_id:
            usuario = get_db().execute(
                "SELECT id, nome, perfil FROM usuarios WHERE id = ?", (usuario_id,)
            ).fetchone()
        if usuario is None:
            session.clear()
            flash("Faça login para continuar.", "warning")
            return redirect(url_for("auth.login"))
        # Mantém o perfil da sessão sincronizado com o cadastro persistido.
        session["perfil"] = usuario["perfil"]
        session["usuario_nome"] = usuario["nome"]
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if session.get("perfil") != "admin":
            flash("Acesso permitido somente ao Administrador.", "danger")
            return redirect(url_for("ui.painel"))
        return view(*args, **kwargs)
    return wrapped
