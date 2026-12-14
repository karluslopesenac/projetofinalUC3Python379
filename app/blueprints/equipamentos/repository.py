"""Repositório de equipamentos.

Só executa SQL. Não contém regras de negócio nem controle de transação
(a transação é aberta pelo service com `transacao()`).
Todos os valores vindos do usuário entram como parâmetros (?).
"""
from app.db import get_db

# Única forma de ordenar: o texto da ordenação nunca vem direto do usuário.
ORDENACOES_PERMITIDAS = {
    "codigo": "e.codigo",
    "nome": "e.nome",
    "valor": "e.valor",
    "data": "e.data_aquisicao",
}

SELECT_LISTA = """
    SELECT e.id, e.codigo, e.nome, e.estado, e.valor,
           c.nome AS categoria, l.nome AS local
    FROM equipamentos e
    JOIN categorias c ON c.id = e.categoria_id
    LEFT JOIN locais l ON l.id = e.local_id
"""

SELECT_FICHA = """
    SELECT e.id, e.codigo, e.nome, e.marca, e.modelo, e.numero_serie,
           e.data_aquisicao, e.valor, e.estado, e.categoria_id, e.local_id,
           c.nome AS categoria, l.nome AS local
    FROM equipamentos e
    JOIN categorias c ON c.id = e.categoria_id
    LEFT JOIN locais l ON l.id = e.local_id
"""


def _filtros(busca=None, categoria_id=None, local_id=None, estado=None):
    """Monta o WHERE e a lista de parâmetros correspondente."""
    condicoes, params = [], []

    if busca:
        termo = f"%{busca}%"
        condicoes.append(
            "(e.codigo LIKE ? OR e.nome LIKE ? OR e.numero_serie LIKE ?)"
        )
        params += [termo, termo, termo]
    if categoria_id:
        condicoes.append("e.categoria_id = ?")
        params.append(categoria_id)
    if local_id:
        condicoes.append("e.local_id = ?")
        params.append(local_id)
    if estado:
        condicoes.append("e.estado = ?")
        params.append(estado)

    where = (" WHERE " + " AND ".join(condicoes)) if condicoes else ""
    return where, params


def listar(ordem="codigo", pagina=1, por_pagina=10, **filtros):
    """Uma página de equipamentos, já com filtros e ordenação."""
    where, params = _filtros(**filtros)
    order = ORDENACOES_PERMITIDAS.get(ordem, "e.codigo")
    sql = f"{SELECT_LISTA}{where} ORDER BY {order} LIMIT ? OFFSET ?"
    params += [por_pagina, (pagina - 1) * por_pagina]
    return get_db().execute(sql, params).fetchall()


def contar(**filtros):
    """Total de equipamentos que atendem aos filtros (para a paginação)."""
    where, params = _filtros(**filtros)
    sql = f"SELECT COUNT(*) FROM equipamentos e{where}"
    return get_db().execute(sql, params).fetchone()[0]


def buscar_por_id(equipamento_id):
    sql = SELECT_FICHA + " WHERE e.id = ?"
    return get_db().execute(sql, (equipamento_id,)).fetchone()


def existe_numero_serie(numero_serie, ignorar_id=None):
    """RN08: verifica se o número de série já existe em outro equipamento."""
    sql = "SELECT 1 FROM equipamentos WHERE numero_serie = ? AND id IS NOT ?"
    return get_db().execute(sql, (numero_serie, ignorar_id)).fetchone() is not None


def proximo_id():
    """Próximo id disponível; usado para montar o código PAT-00001."""
    sql = "SELECT COALESCE(MAX(id), 0) + 1 FROM equipamentos"
    return get_db().execute(sql).fetchone()[0]


def inserir(dados, codigo):
    sql = """
        INSERT INTO equipamentos
            (codigo, nome, marca, modelo, numero_serie, data_aquisicao,
             valor, estado, categoria_id, local_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    params = (
        codigo,
        dados["nome"], dados["marca"], dados["modelo"], dados["numero_serie"],
        dados["data_aquisicao"], dados["valor"], dados["estado"],
        dados["categoria_id"], dados["local_id"],
    )
    cursor = get_db().execute(sql, params)
    return cursor.lastrowid


def atualizar(equipamento_id, dados):
    sql = """
        UPDATE equipamentos
           SET nome = ?, marca = ?, modelo = ?, numero_serie = ?,
               data_aquisicao = ?, valor = ?, estado = ?,
               categoria_id = ?, local_id = ?
         WHERE id = ?
    """
    params = (
        dados["nome"], dados["marca"], dados["modelo"], dados["numero_serie"],
        dados["data_aquisicao"], dados["valor"], dados["estado"],
        dados["categoria_id"], dados["local_id"],
        equipamento_id,
    )
    get_db().execute(sql, params)


def excluir(equipamento_id):
    get_db().execute("DELETE FROM equipamentos WHERE id = ?", (equipamento_id,))


def listar_categorias():
    """Somente leitura: usado nos selects do formulário."""
    return get_db().execute("SELECT id, nome FROM categorias ORDER BY nome").fetchall()


def listar_locais():
    """Somente leitura: usado nos selects do formulário."""
    return get_db().execute("SELECT id, nome FROM locais ORDER BY nome").fetchall()
