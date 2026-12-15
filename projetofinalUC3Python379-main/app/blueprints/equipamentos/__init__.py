"""Blueprint do cadastro de equipamentos (RF12 a RF18).

Registro no create_app():
    from app.blueprints.equipamentos import bp as equipamentos_bp
    app.register_blueprint(equipamentos_bp)
"""
from .routes import bp  # noqa: F401
