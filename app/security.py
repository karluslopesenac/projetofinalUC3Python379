"""Compatibilidade de autorização por perfil para os módulos."""
from functools import wraps
from flask import abort, session
from app.utils import login_required


def perfil_requerido(perfil):
    """Exige login e perfil. Aceita 'administrador' como alias de 'admin'."""
    perfil_normalizado = "admin" if perfil in ("admin", "administrador") else perfil
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if session.get("perfil") != perfil_normalizado:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator
