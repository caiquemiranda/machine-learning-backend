import pytest


def csv(linhas):
    return "tipo_solicitacao,complexidade,tempo_atendimento\n" + "\n".join(linhas)


def enviar(client, conteudo, nome="dados.csv"):
    return client.post("/upload-dados-treinamento/", files={"file": (nome, conteudo.encode())})


def dados(tipo, base):
    return [f"{tipo},{c},{base * c + extra}" for c in range(1, 6) for extra in (-1, 0, 1)]


def id_do_tipo(client, nome):
    return next(t["id"] for t in client.get("/tipos-solicitacao/").json() if t["nome"] == nome)


def prever(client, tipo, complexidade):
    pedido = {"tipo_solicitacao_id": id_do_tipo(client, tipo), "complexidade": complexidade}
    return client.post("/predict/", json=pedido)


def test_fluxo_de_treino_e_previsao(client):
    client.post("/tipos-solicitacao/", json={"nome": "Suporte"})
    assert prever(client, "Suporte", 2).status_code == 400  # ainda sem modelo

    resposta = enviar(client, csv(dados("Suporte", 10)))
    assert resposta.status_code == 200
    assert resposta.json()["metricas"]["r2"] > 0.9
    assert prever(client, "Suporte", 2).json()["tempo_estimado"] == pytest.approx(20, abs=2)


def test_retreino_aprende_os_tipos_novos(client):
    enviar(client, csv(dados("Suporte", 10)))
    enviar(client, csv(dados("Suporte", 10) + dados("Instalação", 60) + dados("Visita", 100)))
    assert prever(client, "Suporte", 2).json()["tempo_estimado"] == pytest.approx(20, abs=6)
    assert prever(client, "Instalação", 2).json()["tempo_estimado"] == pytest.approx(120, abs=6)
    assert prever(client, "Visita", 2).json()["tempo_estimado"] == pytest.approx(200, abs=6)


def test_salva_e_lista_estimativas(client):
    enviar(client, csv(dados("Suporte", 10)))
    pedido = {"tipo_solicitacao_id": id_do_tipo(client, "Suporte"), "complexidade": 3, "tempo_real": 32}
    criada = client.post("/estimativas/", json=pedido)
    assert criada.status_code == 200
    assert criada.json() in client.get("/estimativas/").json()


def test_recusa_tipo_repetido(client):
    client.post("/tipos-solicitacao/", json={"nome": "Orçamento"})
    assert client.post("/tipos-solicitacao/", json={"nome": "Orçamento"}).status_code == 400


def test_recusa_arquivos_invalidos(client):
    assert enviar(client, "a,b\n1,2").status_code == 400
    assert enviar(client, csv([]), nome="dados.txt").status_code == 400


def test_nome_do_arquivo_nao_define_onde_ele_e_salvo(client):
    resposta = enviar(client, csv(dados("Suporte", 10)), nome="pasta/inexistente/dados.csv")
    assert resposta.status_code == 200


def test_recusa_complexidade_fora_da_faixa(client):
    assert client.post("/predict/", json={"tipo_solicitacao_id": 1, "complexidade": 6}).status_code == 422
