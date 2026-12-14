"""Acesso aos dados dos usuários (SQL parametrizado)."""
from app.db import get_db

def buscar_por_email(email):
    return get_db().execute(
        "SELECT * FROM usuarios WHERE email = ? COLLATE NOCASE",
        (email,)
    ).fetchone()

def buscar_por_id(usuario_id):
    return get_db().execute(
        "SELECT id, nome, email, perfil, criado_em FROM usuarios WHERE id = ?",
        (usuario_id,)
    ).fetchone()

def listar_usuarios():
    return get_db().execute(
        "SELECT id, nome, email, perfil, criado_em FROM usuarios ORDER BY nome"
    ).fetchall()

def criar_usuario(nome, email, senha_hash, perfil):
    db = get_db()
    cursor = db.execute(
        """INSERT INTO usuarios (nome, email, senha_hash, perfil)
           VALUES (?, ?, ?, ?)""",
        (nome, email, senha_hash, perfil)
    )
    db.commit()
    return cursor.lastrowid

def atualizar_usuario(usuario_id, nome, email, perfil, senha_hash=None):
    db = get_db()
    if senha_hash:
        db.execute(
            """UPDATE usuarios SET nome=?, email=?, perfil=?,
               senha_hash=? WHERE id=?""",
            (nome, email, perfil, senha_hash, usuario_id)
        )
    else:
        db.execute(
            "UPDATE usuarios SET nome=?, email=?, perfil=? WHERE id=?",
            (nome, email, perfil, usuario_id)
        )
    db.commit()

def excluir_usuario(usuario_id):
    db = get_db()
    db.execute("DELETE FROM usuarios WHERE id = ?", (usuario_id,))
    db.commit()
