"""Consultas reais do painel e do histórico de transferências."""
from datetime import datetime
from app.db import get_db


def listar_locais():
    rows = get_db().execute("SELECT nome FROM locais ORDER BY nome COLLATE NOCASE").fetchall()
    return [row["nome"] for row in rows]


def resumo():
    db = get_db()
    total = db.execute("SELECT COUNT(*) FROM equipamentos").fetchone()[0]
    em_uso = db.execute("SELECT COUNT(*) FROM equipamentos WHERE estado='Em uso'").fetchone()[0]
    disponiveis = db.execute("SELECT COUNT(*) FROM equipamentos WHERE estado='Em estoque'").fetchone()[0]
    manutencao = db.execute("SELECT COUNT(*) FROM equipamentos WHERE estado='Em manutenção'").fetchone()[0]
    transferencias = db.execute("SELECT COUNT(*) FROM transferencias").fetchone()[0]
    return {"total": total, "em_uso": em_uso, "disponiveis": disponiveis,
            "manutencao": manutencao, "transferencias": transferencias}


def listar_transferencias(q=None, inicio=None, fim=None, local=None):
    sql = """
        SELECT t.id, t.data_hora AS data, e.nome AS equipamento,
               lo.nome AS origem, ld.nome AS destino,
               u.nome AS responsavel, COALESCE(t.observacao, '') AS observacao
          FROM transferencias t
          JOIN equipamentos e ON e.id=t.equipamento_id
          JOIN locais lo ON lo.id=t.local_origem_id
          JOIN locais ld ON ld.id=t.local_destino_id
          JOIN usuarios u ON u.id=t.usuario_id
         WHERE 1=1
    """
    params = []
    if q:
        termo = f"%{q}%"
        sql += " AND (e.nome LIKE ? OR e.codigo LIKE ? OR lo.nome LIKE ? OR ld.nome LIKE ? OR u.nome LIKE ? OR t.observacao LIKE ?)"
        params.extend([termo] * 6)
    if inicio:
        sql += " AND date(t.data_hora) >= date(?)"
        params.append(inicio.isoformat())
    if fim:
        sql += " AND date(t.data_hora) <= date(?)"
        params.append(fim.isoformat())
    if local:
        sql += " AND (lo.nome = ? OR ld.nome = ?)"
        params.extend([local, local])
    sql += " ORDER BY datetime(t.data_hora) DESC, t.id DESC"
    rows = get_db().execute(sql, params).fetchall()
    itens = []
    for row in rows:
        item = dict(row)
        try:
            item["data"] = datetime.fromisoformat(item["data"])
        except (TypeError, ValueError):
            item["data"] = datetime.now()
        itens.append(item)
    return itens
