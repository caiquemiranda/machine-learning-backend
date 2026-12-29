import base64

import pytest

SAUDAVEL = {
    "idade": 25, "pressao_arterial": 110, "glicose": 85, "freq_cardiaca": 65,
    "imc": 22, "exercicio_semanal": 6, "fumante": 0,
}
RISCO_ALTO = {
    "idade": 75, "pressao_arterial": 170, "glicose": 180, "freq_cardiaca": 110,
    "imc": 36, "exercicio_semanal": 0.5, "fumante": 1,
}


def test_diferencia_os_perfis_extremos(client):
    saudavel = client.post("/predict", json=SAUDAVEL).json()
    risco = client.post("/predict", json=RISCO_ALTO).json()
    assert saudavel["prediction"] in ("saudavel", "risco_baixo")
    assert risco["prediction"] == "risco_alto"
    assert sum(risco["all_probabilities"].values()) == pytest.approx(1)


@pytest.mark.parametrize("campos", [{"idade": -1}, {"glicose": 900}, {"fumante": 2}])
def test_recusa_valores_fora_da_faixa(client, campos):
    assert client.post("/predict", json={**SAUDAVEL, **campos}).status_code == 422


def test_registra_as_predicoes(client):
    client.post("/predict", json=SAUDAVEL)
    assert client.get("/logs").json()[0]["input_data"] == SAUDAVEL


def test_modelo_inicial_tem_metricas(client):
    metricas = client.get("/metrics/current").json()
    assert metricas["model_name"] == "random_forest"
    assert metricas["accuracy"] > 0.7


def test_gera_os_graficos(client):
    for grafico in ("confusion-matrix", "feature-importance"):
        resposta = client.get(f"/visualizations/{grafico}")
        assert resposta.status_code == 200
        assert base64.b64decode(resposta.json()["image"]).startswith(b"\x89PNG")


def test_modelo_invalido_nao_altera_a_configuracao(client):
    antes = client.get("/model/config").json()
    resposta = client.post("/train", json={"model_type": "inexistente", "parameters": {}})
    assert resposta.status_code == 422
    assert client.get("/model/config").json() == antes


def test_parametro_invalido_nao_altera_a_configuracao(client):
    antes = client.get("/model/config").json()
    pedido = {"model_type": "random_forest", "parameters": {"n_estimators": -5}}
    assert client.post("/train", json=pedido).status_code == 400
    assert client.get("/model/config").json() == antes


def test_retreina_e_aumenta_a_versao(client):
    antes = client.get("/metrics/current").json()["version"]
    pedido = {"model_type": "random_forest", "parameters": {"n_estimators": 20, "max_depth": 5}}
    resposta = client.post("/train", json=pedido)
    assert resposta.status_code == 200
    assert resposta.json()["version"] == antes + 1
    assert client.get("/metrics/current").json()["version"] == antes + 1
    assert client.post("/predict", json=SAUDAVEL).json()["model_version"] == antes + 1
