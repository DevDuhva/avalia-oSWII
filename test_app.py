"""Testes automatizados da API de tarefas (os seis cenários obrigatórios)."""
import pytest
from app import create_app


@pytest.fixture
def client():
    app = create_app({"TESTING": True})
    with app.test_client() as client:
        yield client


@pytest.fixture
def auth_headers(client):
    resposta = client.post(
        "/login", json={"usuario": "aluno", "senha": "123456"}
    )
    assert resposta.status_code == 200
    token = resposta.get_json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_consulta_tarefas(client):
    # Teste de exemplo já implementado.
    resposta = client.get("/tarefas")
    assert resposta.status_code == 200
    assert isinstance(resposta.get_json(), list)
    assert resposta.get_json()[0]["titulo"] == "Estudar Flask"


def test_login_correto(client):
    # POST /login: verificar status 200 e token como texto não vazio.
    resposta = client.post(
        "/login", json={"usuario": "aluno", "senha": "123456"}
    )
    assert resposta.status_code == 200
    corpo = resposta.get_json()
    assert isinstance(corpo, dict)
    token = corpo.get("access_token")
    assert isinstance(token, str)
    assert token.strip() != ""


def test_login_senha_incorreta(client):
    # Verificar status 401 e ausência de access_token.
    resposta = client.post(
        "/login", json={"usuario": "aluno", "senha": "senha-errada"}
    )
    assert resposta.status_code == 401
    corpo = resposta.get_json()
    assert isinstance(corpo, dict)
    assert "access_token" not in corpo


def test_cadastro_sem_token(client):
    # Enviar um título válido sem Authorization.
    # Verificar status 401 e que a lista permaneceu igual.
    antes = client.get("/tarefas").get_json()
    resposta = client.post("/tarefas", json={"titulo": "Tarefa sem token"})
    assert resposta.status_code == 401
    depois = client.get("/tarefas").get_json()
    assert depois == antes


def test_cadastro_com_token(client, auth_headers):
    # Usar client.post(..., json={...}, headers=auth_headers).
    antes = client.get("/tarefas").get_json()
    ids_existentes = {tarefa["id"] for tarefa in antes}
    # Verificar 201, título, situação e ID diferente dos existentes.
    resposta = client.post(
        "/tarefas",
        json={"titulo": "Revisar os testes da API"},
        headers=auth_headers,
    )
    assert resposta.status_code == 201
    tarefa = resposta.get_json()
    assert tarefa["titulo"] == "Revisar os testes da API"
    assert tarefa["situacao"] == "pendente"
    assert tarefa["id"] not in ids_existentes
    # Consultar GET /tarefas e confirmar que a nova tarefa foi persistida.
    depois = client.get("/tarefas").get_json()
    assert len(depois) == len(antes) + 1
    assert tarefa in depois


@pytest.mark.parametrize("dados", [{}, {"titulo": ""}, {"titulo": "   "}])
def test_cadastro_titulo_vazio(client, auth_headers, dados):
    # Enviar cada caso com token válido; verificar 400 e lista inalterada.
    antes = client.get("/tarefas").get_json()
    resposta = client.post("/tarefas", json=dados, headers=auth_headers)
    assert resposta.status_code == 400
    depois = client.get("/tarefas").get_json()
    assert depois == antes
