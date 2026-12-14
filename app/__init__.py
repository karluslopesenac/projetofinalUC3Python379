"""Fábrica da aplicação Flask."""
import os
from flask import Flask
from flask_wtf.csrf import CSRFProtect
from .config import Config

csrf = CSRFProtect()

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)
    csrf.init_app(app)

    from .db import init_app as init_db_app
    init_db_app(app)

    from .blueprints.auth import auth_bp
    app.register_blueprint(auth_bp)

    @app.get("/")
    def index():
        from flask import redirect, url_for, session
        if session.get("usuario_id"):
            return redirect(url_for("auth.usuarios"))
        return redirect(url_for("auth.login"))

    return app
