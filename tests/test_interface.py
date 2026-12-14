def test_painel_carrega_com_cartoes(client):
    r = client.get("/")
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert "Painel inicial" in html
    assert "Em manutenção" in html


def test_historico_lista_transferencias(client):
    r = client.get("/transferencias")
    assert r.status_code == 200
    assert "Notebook Dell 01" in r.get_data(as_text=True)


def test_filtro_por_local(client):
    html = client.get("/transferencias?local=Biblioteca").get_data(as_text=True)
    assert "Caixa de Som JBL" in html
    assert "Notebook Dell 01" not in html


def test_filtro_por_periodo(client):
    html = client.get("/transferencias?inicio=2026-12-09&fim=2026-12-10").get_data(as_text=True)
    assert "Monitor LG 24" in html and "Notebook Dell 02" in html
    assert "Notebook Dell 01" not in html


def test_filtro_por_texto(client):
    html = client.get("/transferencias?q=marina").get_data(as_text=True)
    assert "Impressora HP 402" in html
    assert "Roteador TP-Link" not in html


def test_data_invalida_nao_quebra(client):
    assert client.get("/transferencias?inicio=lixo&fim=99-99-99").status_code == 200


def test_pagina_inexistente_retorna_404(client):
    r = client.get("/nao-existe")
    assert r.status_code == 404
    assert "Voltar ao painel" in r.get_data(as_text=True)


def test_arquivos_estaticos_existem(client):
    assert client.get("/static/css/style.css").status_code == 200
    assert client.get("/static/js/app.js").status_code == 200
