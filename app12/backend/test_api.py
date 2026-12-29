import pytest


def classificar(client, texto):
    return client.post("/classify-feedback", json={"text": texto})


@pytest.mark.parametrize(
    "texto, positivo",
    [
        ("Produto excelente, adorei o resultado.", True),
        ("Eu recomendo o produto. É muito bom.", True),
        ("Serviço péssimo, odiei o atendimento.", False),
        ("Produto horrível e decepcionante.", False),
        ("Eu não recomendo o produto.", False),
        ("Não gostei do produto.", False),
    ],
)
def test_classifica_o_sentimento(client, texto, positivo):
    resposta = classificar(client, texto)
    assert resposta.status_code == 200
    assert resposta.json()["is_positive"] is positivo
    assert 0.5 <= resposta.json()["confidence"] <= 1


@pytest.mark.parametrize("texto", ["", "   "])
def test_recusa_texto_vazio(client, texto):
    assert classificar(client, texto).status_code == 400


def test_lista_do_mais_recente_para_o_mais_antigo(client):
    classificar(client, "Produto bom.")
    classificar(client, "Produto ruim.")
    textos = [f["text"] for f in client.get("/feedbacks").json()]
    assert textos[:2] == ["Produto ruim.", "Produto bom."]


def test_classifica_um_arquivo(client):
    arquivo = {"file": ("feedback.txt", "Produto maravilhoso, adorei!".encode("utf-8"))}
    resposta = client.post("/upload-feedback-file", files=arquivo)
    assert resposta.status_code == 200
    assert resposta.json()["is_positive"] is True


def test_recusa_arquivo_que_nao_e_texto(client):
    arquivo = {"file": ("foto.png", b"\x89PNG\xff\xfe\x00")}
    assert client.post("/upload-feedback-file", files=arquivo).status_code == 400
