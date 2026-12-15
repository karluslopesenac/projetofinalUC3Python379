"""Regras de autenticação e permissões."""
import re
from werkzeug.security import check_password_hash, generate_password_hash
from . import repository

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def autenticar(email, senha):
    usuario = repository.buscar_por_email(email.strip())
    if usuario and check_password_hash(usuario["senha_hash"], senha):
        return usuario
    return None

def validar_usuario(nome, email, senha, perfil, exigir_senha=True):
    erros = []
    nome, email = nome.strip(), email.strip().lower()
    if not nome:
        erros.append("Informe o nome.")
    if not EMAIL_RE.match(email):
        erros.append("Informe um e-mail válido.")
    if perfil not in ("admin", "consulta"):
        erros.append("Perfil inválido.")
    if exigir_senha and len(senha) < 8:
        erros.append("A senha deve ter pelo menos 8 caracteres.")
    return erros

def hash_senha(senha):
    return generate_password_hash(senha)

def eh_administrador(usuario):
    return usuario is not None and usuario["perfil"] == "admin"
