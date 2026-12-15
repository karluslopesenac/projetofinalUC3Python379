"""Fábrica da aplicação Flask Vértice Patrimônio."""
import sqlite3
from flask import Flask, abort, redirect, session, url_for
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import generate_password_hash
from .config import Config

csrf = CSRFProtect()


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    app.config.setdefault("SECRET_KEY", "chave-local-dev-troque-em-producao")

    import os
    os.makedirs(app.instance_path, exist_ok=True)
    csrf.init_app(app)

    from .db import init_app as init_db_app, init_db, get_db
    init_db_app(app)
    with app.app_context():
        init_db()

    from .blueprints.auth import auth_bp
    from .blueprints.categorias import bp as categorias_bp
    from .blueprints.locais import bp as locais_bp
    from .blueprints.equipamentos import bp as equipamentos_bp
    from .ui.routes import bp as ui_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(categorias_bp, url_prefix="/categorias")
    app.register_blueprint(locais_bp, url_prefix="/locais")
    app.register_blueprint(equipamentos_bp)
    app.register_blueprint(ui_bp)

    @app.context_processor
    def disponibilizar_usuario_atual():
        usuario_id = session.get("usuario_id")
        usuario = None
        if usuario_id:
            usuario = get_db().execute(
                "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?", (usuario_id,)
            ).fetchone()
        return {"usuario_atual": usuario}

    import click
    @app.cli.command("criar-admin")
    @click.option("--nome", prompt="Nome do administrador")
    @click.option("--email", prompt="E-mail")
    @click.option("--senha", prompt=True, hide_input=True, confirmation_prompt=True)
    def criar_admin(nome, email, senha):
        if len(senha) < 8:
            raise click.ClickException("A senha deve ter pelo menos 8 caracteres.")
        init_db()
        try:
            get_db().execute(
                "INSERT INTO usuarios (nome,email,senha_hash,perfil) VALUES (?,?,?,'admin')",
                (nome.strip(), email.strip().lower(), generate_password_hash(senha)),
            )
            get_db().commit()
        except sqlite3.IntegrityError:
            raise click.ClickException("Já existe usuário com esse e-mail.")
        click.echo("Administrador criado com sucesso.")

    @app.errorhandler(403)
    def proibido(_erro):
        return "Acesso não autorizado.", 403

    return app
