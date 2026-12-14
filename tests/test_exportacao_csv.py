def test_csv_tem_tipo_e_nome_de_arquivo(client):
    r = client.get("/transferencias/exportar.csv")
    assert r.status_code == 200
    assert r.mimetype == "text/csv"
    assert "attachment" in r.headers["Content-Disposition"]
    assert ".csv" in r.headers["Content-Disposition"]


def test_csv_tem_bom_utf8_e_cabecalho(client):
    dados = client.get("/transferencias/exportar.csv").data
    assert dados.startswith(b"\xef\xbb\xbf")
    primeira = dados.decode("utf-8-sig").splitlines()[0]
    assert primeira == "ID;Data/Hora;Equipamento;Origem;Destino;Responsável;Observação"


def test_csv_respeita_filtros(client):
    texto = client.get("/transferencias/exportar.csv?local=Biblioteca").data.decode("utf-8-sig")
    assert "Caixa de Som JBL" in texto
    assert "Notebook Dell 01" not in texto


def test_csv_neutraliza_formulas(client):
    texto = client.get("/transferencias/exportar.csv").data.decode("utf-8-sig")
    assert ";'=Enviado para reparo" in texto
    assert ";=Enviado para reparo" not in texto


def test_botao_exportar_preserva_filtros(client):
    html = client.get("/transferencias?local=Biblioteca").get_data(as_text=True)
    assert "exportar.csv?local=Biblioteca" in html
