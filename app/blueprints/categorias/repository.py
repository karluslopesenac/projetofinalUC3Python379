from app.db import get_db


def listar(busca=""):
    """Lista categorias e a quantidade de equipamentos associados."""
    return get_db().execute(
        '''
        SELECT c.id, c.nome, c.descricao, COUNT(e.id) AS total_equipamentos
        FROM categorias AS c
        LEFT JOIN equipamentos AS e ON e.categoria_id = c.id
        WHERE c.nome LIKE ?
        GROUP BY c.id, c.nome, c.descricao
        ORDER BY c.nome COLLATE NOCASE
        ''',
        (f"%{busca.strip()}%",)
    ).fetchall()


def buscar_por_id(categoria_id):
    return get_db().execute(
        "SELECT id, nome, descricao FROM categorias WHERE id = ?",
        (categoria_id,)
    ).fetchone()


def criar(nome, descricao):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO categorias (nome, descricao) VALUES (?, ?)",
        (nome, descricao)
    )
    db.commit()
    return cursor.lastrowid


def atualizar(categoria_id, nome, descricao):
    db = get_db()
    db.execute(
        "UPDATE categorias SET nome = ?, descricao = ? WHERE id = ?",
        (nome, descricao, categoria_id)
    )
    db.commit()


def excluir(categoria_id):
    db = get_db()
    db.execute("DELETE FROM categorias WHERE id = ?", (categoria_id,))
    db.commit()
