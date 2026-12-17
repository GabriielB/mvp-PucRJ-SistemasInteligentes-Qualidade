import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

# banco em memória, para os testes não mexerem no banco da aplicação
engine_teste = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
SessionTeste = sessionmaker(bind=engine_teste)


def get_db_teste():
    db = SessionTeste()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = get_db_teste

PACIENTE = {
    "nome": "Maria Souza",
    "age": 75, "anaemia": 0, "creatinine_phosphokinase": 582,
    "ejection_fraction": 30, "high_blood_pressure": 1, "platelets": 263358,
    "serum_creatinine": 1.83, "serum_sodium": 134,
}


@pytest.fixture
def client():
    Base.metadata.create_all(engine_teste)
    yield TestClient(app)
    Base.metadata.drop_all(engine_teste)


def test_adicionar_paciente(client):
    resposta = client.post("/paciente", json=PACIENTE)
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["nome"] == "Maria Souza"
    assert dados["obito"] == 1
    assert 0 <= dados["probabilidade"] <= 1


def test_adicionar_paciente_repetido(client):
    client.post("/paciente", json=PACIENTE)
    resposta = client.post("/paciente", json=PACIENTE)
    assert resposta.status_code == 409


def test_valor_fora_da_faixa(client):
    resposta = client.post("/paciente", json={**PACIENTE, "age": 300})
    assert resposta.status_code == 422


def test_listar_pacientes(client):
    client.post("/paciente", json=PACIENTE)
    client.post("/paciente", json={**PACIENTE, "nome": "João Lima"})
    resposta = client.get("/pacientes")
    assert resposta.status_code == 200
    assert len(resposta.json()) == 2


def test_buscar_paciente(client):
    client.post("/paciente", json=PACIENTE)
    assert client.get("/paciente", params={"nome": "Maria Souza"}).status_code == 200
    assert client.get("/paciente", params={"nome": "Ninguém"}).status_code == 404


def test_remover_paciente(client):
    client.post("/paciente", json=PACIENTE)
    assert client.delete("/paciente", params={"nome": "Maria Souza"}).status_code == 200
    assert client.get("/pacientes").json() == []
    assert client.delete("/paciente", params={"nome": "Maria Souza"}).status_code == 404
