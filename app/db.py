"""Conexão, transações e inicialização do SQLite."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from flask import current_app, g


def get_db():
    if "db" not in g:
        database = current_app.config["DATABASE"]
        Path(database).parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(database)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
        g.db.execute("PRAGMA busy_timeout = 5000")
    return g.db


def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@contextmanager
def transacao():
    """Abre uma transação atômica, com rollback automático em caso de erro."""
    db = get_db()
    try:
        db.execute("BEGIN")
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise


def init_db():
    db = get_db()
    schema_path = Path(current_app.root_path).parent / "schema.sql"
    db.executescript(schema_path.read_text(encoding="utf-8"))
    # Migração simples e segura para bancos criados por versões anteriores.
    colunas = {row["name"] for row in db.execute("PRAGMA table_info(transferencias)").fetchall()}
    if "observacao" not in colunas:
        db.execute("ALTER TABLE transferencias ADD COLUMN observacao TEXT")
    db.commit()


def init_app(app):
    app.teardown_appcontext(close_db)

    @app.cli.command("init-db")
    def init_db_command():
        init_db()
        print("Banco de dados inicializado.")
