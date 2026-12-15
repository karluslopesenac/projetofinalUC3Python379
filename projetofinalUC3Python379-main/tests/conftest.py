import pytest
from werkzeug.security import generate_password_hash
from app import create_app


@pytest.fixture()
def app(tmp_path):
    database = tmp_path / "teste.db"
    application = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SECRET_KEY": "test-secret",
        "DATABASE": str(database),
    })
    with application.app_context():
        from app.db import get_db
        db = get_db()
        db.execute("INSERT INTO usuarios(nome,email,senha_hash,perfil) VALUES(?,?,?,'admin')",
                   ("Admin Teste", "admin@teste.com", generate_password_hash("Senha123!")))
        locais = ["Almoxarifado", "Biblioteca", "Laboratório 1", "Laboratório 2", "Sala dos Professores"]
        local_ids = {}
        for nome in locais:
            cur = db.execute("INSERT INTO locais(nome,unidade,tipo) VALUES(?, 'Matriz', 'Sala')", (nome,))
            local_ids[nome] = cur.lastrowid
        cat = db.execute("INSERT INTO categorias(nome) VALUES('Informática')").lastrowid
        assets = [
            ("Notebook Dell 01", "Em uso", "Almoxarifado", "Laboratório 1"),
            ("Projetor Epson X7", "Em estoque", "Sala dos Professores", "Almoxarifado"),
            ("Impressora HP 402", "Em manutenção", "Biblioteca", "Almoxarifado"),
            ("Roteador TP-Link", "Em uso", "Almoxarifado", "Laboratório 2"),
            ("Switch Cisco 8p", "Em manutenção", "Laboratório 2", "Almoxarifado"),
            ("Caixa de Som JBL", "Em uso", "Almoxarifado", "Biblioteca"),
            ("Monitor LG 24", "Em estoque", "Laboratório 1", "Sala dos Professores"),
            ("Notebook Dell 02", "Em estoque", "Almoxarifado", "Laboratório 1"),
        ]
        dias = [1, 2, 3, 4, 7, 8, 9, 10]
        for i, (nome, estado, origem, destino) in enumerate(assets, 1):
            cur = db.execute("""INSERT INTO equipamentos
                (codigo,nome,numero_serie,categoria_id,local_id,data_aquisicao,valor,estado)
                VALUES(?,?,?,?,?,?,?,?)""",
                (f"PAT-{i:05d}", nome, f"SERIE-{i:05d}", cat, local_ids[destino], "2026-01-10", 1000, estado))
            obs = "=Enviado para reparo" if i == 5 else ""
            db.execute("""INSERT INTO transferencias
                (equipamento_id,local_origem_id,local_destino_id,usuario_id,data_hora,observacao)
                VALUES(?,?,?,?,?,?)""",
                (cur.lastrowid, local_ids[origem], local_ids[destino], 1,
                 f"2026-12-{dias[i-1]:02d} 08:30:00", obs))
        db.commit()
    return application


@pytest.fixture()
def client(app):
    client = app.test_client()
    client.post("/auth/login", data={"email": "admin@teste.com", "senha": "Senha123!"})
    return client
