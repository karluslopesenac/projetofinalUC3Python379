from app.db import get_db


def listar(busca=""):
    """Lista locais e a quantidade de equipamentos atualmente armazenados."""
    return get_db().execute(
        '''
        SELECT l.id, l.nome, l.unidade, l.tipo, l.descricao, l.responsavel,
               COUNT(e.id) AS total_equipamentos
        FROM locais AS l
        LEFT JOIN equipamentos AS e ON e.local_id = l.id
        WHERE l.nome LIKE ?
        GROUP BY l.id, l.nome, l.unidade, l.tipo, l.descricao, l.responsavel
        ORDER BY l.unidade COLLATE NOCASE, l.nome COLLATE NOCASE
        ''',
        (f"%{busca.strip()}%",)
    ).fetchall()


def buscar_por_id(local_id):
    return get_db().execute(
        '''
        SELECT id, nome, unidade, tipo, descricao, responsavel
        FROM locais WHERE id = ?
        ''',
        (local_id,)
    ).fetchone()


def criar(dados):
    db = get_db()
    cursor = db.execute(
        '''
        INSERT INTO locais (nome, unidade, tipo, descricao, responsavel)
        VALUES (?, ?, ?, ?, ?)
        ''',
        dados
    )
    db.commit()
    return cursor.lastrowid


def atualizar(local_id, dados):
    db = get_db()
    db.execute(
        '''
        UPDATE locais
        SET nome = ?, unidade = ?, tipo = ?, descricao = ?, responsavel = ?
        WHERE id = ?
        ''',
        (*dados, local_id)
    )
    db.commit()


def excluir(local_id):
    db = get_db()
    db.execute("DELETE FROM locais WHERE id = ?", (local_id,))
    db.commit()
