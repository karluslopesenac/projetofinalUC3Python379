"""Rotas de login, logout e gerenciamento de usuários."""
from functools import wraps
import sqlite3
from flask import (
    flash, redirect, render_template, request, session, url_for
)
from . import auth_bp
from . import repository, services

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("usuario_id"):
            flash("Faça login para continuar.", "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped

def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        usuario = repository.buscar_por_id(session["usuario_id"])
        if not services.eh_administrador(usuario):
            flash("Acesso permitido somente ao Administrador.", "danger")
            return redirect(url_for("auth.usuarios"))
        return view(*args, **kwargs)
    return wrapped

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("usuario_id"):
        return redirect(url_for("auth.usuarios"))
    if request.method == "POST":
        email = request.form.get("email", "")
        senha = request.form.get("senha", "")
        usuario = services.autenticar(email, senha)
        if usuario:
            session.clear()
            session["usuario_id"] = usuario["id"]
            session["usuario_nome"] = usuario["nome"]
            session["perfil"] = usuario["perfil"]
            flash("Login realizado com sucesso.", "success")
            return redirect(url_for("auth.usuarios"))
        flash("E-mail ou senha inválidos.", "danger")
    return render_template("auth/login.html")

@auth_bp.post("/logout")
@login_required
def logout():
    session.clear()
    flash("Sessão encerrada.", "success")
    return redirect(url_for("auth.login"))

@auth_bp.get("/usuarios")
@login_required
def usuarios():
    return render_template(
        "auth/usuarios.html",
        usuarios=repository.listar_usuarios(),
        perfil=session.get("perfil")
    )

@auth_bp.route("/usuarios/novo", methods=["GET", "POST"])
@admin_required
def novo_usuario():
    if request.method == "POST":
        nome = request.form.get("nome", "")
        email = request.form.get("email", "")
        senha = request.form.get("senha", "")
        perfil = request.form.get("perfil", "")
        erros = services.validar_usuario(nome, email, senha, perfil)
        if erros:
            for erro in erros:
                flash(erro, "danger")
        else:
            try:
                repository.criar_usuario(
                    nome.strip(), email.strip().lower(),
                    services.hash_senha(senha), perfil
                )
                flash("Usuário cadastrado.", "success")
                return redirect(url_for("auth.usuarios"))
            except sqlite3.IntegrityError:
                flash("Este e-mail já está cadastrado.", "danger")
    return render_template("auth/form_usuario.html", usuario=None)

@auth_bp.route("/usuarios/<int:usuario_id>/editar", methods=["GET", "POST"])
@admin_required
def editar_usuario(usuario_id):
    usuario = repository.buscar_por_id(usuario_id)
    if not usuario:
        flash("Usuário não encontrado.", "danger")
        return redirect(url_for("auth.usuarios"))
    if request.method == "POST":
        nome = request.form.get("nome", "")
        email = request.form.get("email", "")
        senha = request.form.get("senha", "")
        perfil = request.form.get("perfil", "")
        erros = services.validar_usuario(
            nome, email, senha, perfil, exigir_senha=bool(senha)
        )
        if erros:
            for erro in erros:
                flash(erro, "danger")
        elif usuario_id == session["usuario_id"] and perfil != "admin":
            flash("Você não pode retirar seu próprio perfil de Administrador.", "danger")
        else:
            try:
                repository.atualizar_usuario(
                    usuario_id, nome.strip(), email.strip().lower(), perfil,
                    services.hash_senha(senha) if senha else None
                )
                flash("Usuário atualizado.", "success")
                return redirect(url_for("auth.usuarios"))
            except sqlite3.IntegrityError:
                flash("Este e-mail já está cadastrado.", "danger")
    return render_template("auth/form_usuario.html", usuario=usuario)

@auth_bp.post("/usuarios/<int:usuario_id>/excluir")
@admin_required
def excluir_usuario(usuario_id):
    if usuario_id == session["usuario_id"]:
        flash("Você não pode excluir seu próprio usuário.", "danger")
    elif not repository.buscar_por_id(usuario_id):
        flash("Usuário não encontrado.", "danger")
    else:
        try:
            repository.excluir_usuario(usuario_id)
            flash("Usuário excluído.", "success")
        except sqlite3.IntegrityError:
            flash("Não é possível excluir este usuário porque há registros vinculados.", "danger")
    return redirect(url_for("auth.usuarios"))
