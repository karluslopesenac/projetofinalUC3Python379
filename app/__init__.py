"""Fábrica da aplicação.

Na integração (dia 4), as Pessoas 1-3 registram seus blueprints aqui,
ao lado do blueprint de interface (`app.ui`).
"""
from flask import Flask


def create_app(config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "troque-em-producao"
    if config:
        app.config.update(config)

    from .ui import bp as ui_bp

    app.register_blueprint(ui_bp)
    return app
