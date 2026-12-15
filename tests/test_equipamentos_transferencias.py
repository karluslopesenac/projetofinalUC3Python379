def test_lista_equipamentos_requer_login(app):
    client = app.test_client()
    resposta = client.get("/equipamentos/")
    assert resposta.status_code == 302
    assert "/auth/login" in resposta.headers["Location"]


def test_administrador_cadastra_equipamento(client):
    resposta = client.post("/equipamentos/novo", data={
        "nome": "Desktop de teste",
        "marca": "Dell",
        "modelo": "Optiplex",
        "numero_serie": "SERIE-NOVA-001",
        "data_aquisicao": "2026-01-10",
        "valor": "2500,00",
        "estado": "Em uso",
        "categoria_id": "1",
        "local_id": "1",
    }, follow_redirects=True)
    assert resposta.status_code == 200
    assert "PAT-00009" in resposta.get_data(as_text=True)


def test_transferencia_atualiza_local_do_equipamento(client, app):
    resposta = client.post("/transferencias/nova", data={
        "equipamento_id": "1",
        "destino_id": "2",
        "observacao": "Mudança de sala",
    }, follow_redirects=True)
    assert resposta.status_code == 200
    assert "Transferência registrada com sucesso" in resposta.get_data(as_text=True)
    with app.app_context():
        from app.db import get_db
        equipamento = get_db().execute("SELECT local_id FROM equipamentos WHERE id=1").fetchone()
        assert equipamento["local_id"] == 2


def test_consulta_nao_pode_registrar_transferencia(app):
    from werkzeug.security import generate_password_hash
    with app.app_context():
        from app.db import get_db
        get_db().execute("INSERT INTO usuarios(nome,email,senha_hash,perfil) VALUES(?,?,?,'consulta')",
                         ("Leitor", "leitor@teste.com", generate_password_hash("Senha123!")))
        get_db().commit()
    client = app.test_client()
    client.post("/auth/login", data={"email": "leitor@teste.com", "senha": "Senha123!"})
    resposta = client.post("/transferencias/nova", data={"equipamento_id": "1", "destino_id": "2"})
    assert resposta.status_code == 302
