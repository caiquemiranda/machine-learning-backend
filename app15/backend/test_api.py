import pytest

SENHA = "senha-de-teste"
AMOSTRA = {"feature1": 5, "feature2": 1}


def entrar(client, usuario, senha):
    resposta = client.post("/api/token", data={"username": usuario, "password": senha})
    assert resposta.status_code == 200, resposta.text
    return {"Authorization": f"Bearer {resposta.json()['access_token']}"}


def novo_usuario(client, nome):
    dados = {"email": f"{nome}@example.com", "username": nome, "password": SENHA}
    resposta = client.post("/api/users", json=dados)
    assert resposta.status_code == 200, resposta.text
    return entrar(client, nome, SENHA)


@pytest.fixture(scope="module")
def ana(client):
    return novo_usuario(client, "ana")


@pytest.fixture(scope="module")
def admin(client):
    return entrar(client, "admin", "senha-usada-somente-nos-testes")


def test_cadastro_nao_devolve_a_senha(client, ana):
    perfil = client.get("/api/users/me", headers=ana).json()
    assert perfil["username"] == "ana"
    assert perfil["is_admin"] is False
    assert not any("password" in campo for campo in perfil)


def test_recusa_cadastro_repetido(client, ana):
    dados = {"email": "ana@example.com", "username": "outra", "password": SENHA}
    assert client.post("/api/users", json=dados).status_code == 400


def test_exige_login(client):
    assert client.get("/api/predictions").status_code == 401
    assert client.get("/api/stats", headers={"Authorization": "Bearer falso"}).status_code == 401
    assert client.post("/api/token", data={"username": "ana", "password": "x"}).status_code == 401


def test_area_administrativa_so_para_admin(client, ana, admin):
    for rota in ("/api/admin/users", "/api/admin/logs"):
        assert client.get(rota, headers=ana).status_code == 403
        assert client.get(rota, headers=admin).status_code == 200


def test_previsoes_dos_dois_tipos(client, ana):
    for tipo, campo in (("classifier", "class"), ("regressor", "value")):
        pedido = {"prediction_type": tipo, "input_data": AMOSTRA}
        resposta = client.post("/api/predictions", json=pedido, headers=ana)
        assert resposta.status_code == 200, resposta.text
        assert campo in resposta.json()["output_data"]


def test_cada_usuario_ve_so_as_suas_previsoes(client, ana):
    pedido = {"prediction_type": "regressor", "input_data": AMOSTRA}
    client.post("/api/predictions", json=pedido, headers=ana)
    bia = novo_usuario(client, "bia")
    assert client.get("/api/predictions", headers=bia).json() == []
    assert len(client.get("/api/predictions", headers=ana).json()) >= 1


def test_registra_as_acoes(client, ana):
    registros = client.get("/api/logs", headers=ana).json()
    login = next(r for r in registros if r["action"] == "login")
    assert login["details"] == {"method": "form"}


@pytest.mark.parametrize(
    "pedido",
    [
        {"prediction_type": "inexistente", "input_data": AMOSTRA},
        {"prediction_type": "regressor", "input_data": {"outra": 1}},
    ],
)
def test_recusa_previsao_invalida(client, ana, pedido):
    assert client.post("/api/predictions", json=pedido, headers=ana).status_code in (400, 422)


def treinar(client, usuario, nome, features, target):
    pedido = {
        "model_type": "regressor", "model_name": nome,
        "training_data": {"features": features, "target": target},
    }
    return client.post("/api/models/train", json=pedido, headers=usuario)


def test_treina_e_consulta_as_metricas(client, ana):
    features = [{"x": i} for i in range(10)]
    assert treinar(client, ana, "vendas", features, list(range(10))).status_code == 200
    metricas = client.get("/api/models/regressor/vendas/metrics", headers=ana).json()["metrics"]
    assert metricas["r2"] > 0.9
    # "venda" é o começo de "vendas", mas é outro modelo
    outro = client.get("/api/models/regressor/venda/metrics", headers=ana).json()
    assert outro["metrics"] == {}


def test_recusa_treino_invalido(client, ana):
    assert treinar(client, ana, "ruim", [{"x": 1}], [1, 2]).status_code == 400
    assert treinar(client, ana, "../fora", [{"x": 1}], [1]).status_code == 422
