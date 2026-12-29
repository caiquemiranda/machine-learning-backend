import pytest

CASA = {"area": 2000, "bedrooms": 3, "bathrooms": 2, "stories": 2, "parking": 1, "age": 10}


def prever(client, **campos):
    return client.post("/predict", json={**CASA, **campos})


def test_preve_um_preco_proximo_do_esperado(client):
    resposta = prever(client)
    assert resposta.status_code == 200
    # Fórmula que gera os dados: 2000*100 + 3*20000 + 2*15000 + 2*10000 + 5000 - 10*1000
    assert resposta.json()["predicted_price"] == pytest.approx(305_000, rel=0.05)


def test_casa_maior_custa_mais(client):
    menor = prever(client, area=1000).json()["predicted_price"]
    maior = prever(client, area=4000).json()["predicted_price"]
    assert maior > menor


def test_lista_as_previsoes_salvas(client):
    antes = len(client.get("/predictions").json())
    preco = prever(client).json()["predicted_price"]
    previsoes = client.get("/predictions").json()
    assert len(previsoes) == antes + 1
    assert previsoes[-1]["predicted_price"] == preco


@pytest.mark.parametrize(
    "campos", [{"area": -50}, {"area": 0}, {"bedrooms": -1}, {"age": -3}, {"area": "grande"}]
)
def test_recusa_valores_invalidos(client, campos):
    assert prever(client, **campos).status_code == 422
