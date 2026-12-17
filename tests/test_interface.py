def _corpo_tabela(html):
    """Trecho da tabela de transferências, sem o formulário e os selects."""
    return html.split("<tbody>", 1)[1].split("</tbody>", 1)[0]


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
    tabela = _corpo_tabela(html)
    assert "Caixa de Som JBL" in tabela
    assert "Notebook Dell 01" not in tabela


def test_filtro_por_periodo(client):
    html = client.get("/transferencias?inicio=2026-12-07&fim=2026-12-08").get_data(as_text=True)
    tabela = _corpo_tabela(html)
    assert "Switch Cisco 8p" in tabela and "Caixa de Som JBL" in tabela
    assert "Notebook Dell 01" not in tabela


def test_filtro_por_texto(client):
    html = client.get("/transferencias?q=admin").get_data(as_text=True)
    assert "Notebook Dell 01" in html


def test_data_invalida_nao_quebra(client):
    assert client.get("/transferencias?inicio=lixo&fim=99-99-99").status_code == 200


def test_pagina_inexistente_retorna_404(client):
    r = client.get("/nao-existe")
    assert r.status_code == 404
    assert "Voltar ao painel" in r.get_data(as_text=True)


def test_arquivos_estaticos_existem(client):
    assert client.get("/static/css/style.css").status_code == 200
    assert client.get("/static/js/app.js").status_code == 200
