import sqlite3
import pytest

from app.blueprints.categorias import services as categorias
from app.blueprints.locais import services as locais


@pytest.fixture
def banco_teste(tmp_path, monkeypatch):
    """Banco isolado para testar somente os serviços da Pessoa 3."""
    db_path = tmp_path / "pessoa3.db"
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript('''
        CREATE TABLE categorias (
            id INTEGER PRIMARY KEY,
            nome TEXT NOT NULL COLLATE NOCASE UNIQUE,
            descricao TEXT
        );
        CREATE TABLE locais (
            id INTEGER PRIMARY KEY,
            nome TEXT NOT NULL COLLATE NOCASE,
            unidade TEXT NOT NULL,
            tipo TEXT NOT NULL,
            descricao TEXT,
            responsavel TEXT,
            UNIQUE(nome, unidade)
        );
        CREATE TABLE usuarios (
            id INTEGER PRIMARY KEY,
            nome TEXT NOT NULL
        );
        CREATE TABLE equipamentos (
            id INTEGER PRIMARY KEY,
            categoria_id INTEGER NOT NULL REFERENCES categorias(id) ON DELETE RESTRICT,
            local_id INTEGER NOT NULL REFERENCES locais(id) ON DELETE RESTRICT
        );
        CREATE TABLE transferencias (
            id INTEGER PRIMARY KEY,
            equipamento_id INTEGER REFERENCES equipamentos(id) ON DELETE CASCADE,
            local_origem_id INTEGER REFERENCES locais(id) ON DELETE RESTRICT,
            local_destino_id INTEGER REFERENCES locais(id) ON DELETE RESTRICT
        );
    ''')
    connection.commit()
    connection.close()

    class FakeDB:
        def __init__(self):
            self.conn = sqlite3.connect(db_path)
            self.conn.row_factory = sqlite3.Row
            self.conn.execute("PRAGMA foreign_keys = ON")

        def execute(self, sql, params=()):
            return self.conn.execute(sql, params)

        def commit(self):
            self.conn.commit()

    fake = FakeDB()
    monkeypatch.setattr("app.blueprints.categorias.repository.get_db", lambda: fake)
    monkeypatch.setattr("app.blueprints.locais.repository.get_db", lambda: fake)
    yield fake
    fake.conn.close()


def test_categoria_nome_obrigatorio(banco_teste):
    ok, mensagem = categorias.salvar_categoria("  ")
    assert not ok
    assert "obrigatório" in mensagem


def test_categoria_nao_repete_ignorando_maiusculas(banco_teste):
    assert categorias.salvar_categoria("Notebook")[0]
    ok, mensagem = categorias.salvar_categoria("notebook")
    assert not ok
    assert "Já existe" in mensagem


def test_local_unico_por_unidade(banco_teste):
    dados = {"nome": "Sala 1", "unidade": "Matriz", "tipo": "Sala"}
    assert locais.salvar_local(dados)[0]
    ok, _ = locais.salvar_local(dados)
    assert not ok
    # Mesmo nome em outra unidade é permitido pela restrição composta.
    dados_outra_unidade = {**dados, "unidade": "Filial 1"}
    assert locais.salvar_local(dados_outra_unidade)[0]


def test_local_exige_campos_principais(banco_teste):
    ok, mensagem = locais.salvar_local({"nome": "Sala", "unidade": "", "tipo": "Sala"})
    assert not ok
    assert "unidade" in mensagem


def test_categoria_vinculada_nao_pode_ser_excluida(banco_teste):
    categorias.salvar_categoria("Notebook")
    categoria_id = banco_teste.execute("SELECT id FROM categorias").fetchone()["id"]
    locais.salvar_local({"nome": "Depósito", "unidade": "Matriz", "tipo": "Depósito"})
    local_id = banco_teste.execute("SELECT id FROM locais").fetchone()["id"]
    banco_teste.execute(
        "INSERT INTO equipamentos(categoria_id, local_id) VALUES (?, ?)",
        (categoria_id, local_id)
    )
    banco_teste.commit()
    ok, mensagem = categorias.excluir_categoria(categoria_id)
    assert not ok
    assert "Não é possível excluir" in mensagem


def test_local_com_equipamento_nao_pode_ser_excluido(banco_teste):
    categorias.salvar_categoria("Notebook")
    locais.salvar_local({"nome": "Depósito", "unidade": "Matriz", "tipo": "Depósito"})
    categoria_id = banco_teste.execute("SELECT id FROM categorias").fetchone()["id"]
    local_id = banco_teste.execute("SELECT id FROM locais").fetchone()["id"]
    banco_teste.execute(
        "INSERT INTO equipamentos(categoria_id, local_id) VALUES (?, ?)",
        (categoria_id, local_id)
    )
    banco_teste.commit()
    ok, mensagem = locais.excluir_local(local_id)
    assert not ok
    assert "Não é possível excluir" in mensagem
