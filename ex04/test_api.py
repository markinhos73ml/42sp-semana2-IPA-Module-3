from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker, Session

from api import app
from database import get_db, engine
from models import Base

# Cria um engine dedicado para testes
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


# Fixture para criar e limpar as tabelas antes/depois de cada teste
@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


# Fixture que cria um TestClient com dependência de banco sobreposta
@pytest.fixture(scope="function")
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        try:
            yield db_session
        finally:
            db_session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ================== TESTES DE CONTAS ==================

def test_create_account_success(client: TestClient) -> None:
    payload = {"id": 1, "name": "John Doe", "email": "john@example.com"}
    response = client.put("/accounts", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["name"] == "John Doe"
    assert data["email"] == "john@example.com"


def test_create_account_conflict(client: TestClient) -> None:
    payload = {"id": 2, "name": "Jane Doe", "email": "jane@example.com"}

    # Cria a primeira conta
    client.put("/accounts", json=payload)

    # Tenta criar novamente com o mesmo id
    response = client.put("/accounts", json=payload)

    assert response.status_code == 409
    assert response.json()["detail"] == "Account already exists."


# ================== TESTES DE OPERAÇÕES ==================

def test_create_operation_success(client: TestClient) -> None:
    # Cria uma conta
    client.put("/accounts", json={"id": 3, "name": "Bob", "email": "bob@example.com"})

    # Adiciona operação
    response = client.post(
        "/accounts/3/operations",
        json={"type": "credit", "amount": 150.0},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["type"] == "credit"
    assert data["amount"] == 150.0
    assert "id" in data


def test_create_operation_account_not_found(client: TestClient) -> None:
    response = client.post(
        "/accounts/999/operations",
        json={"type": "debit", "amount": 50.0},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Account not found."


def test_list_operations_success(client: TestClient) -> None:
    # Cria uma conta e operação
    client.put("/accounts", json={"id": 4, "name": "Eve", "email": "eve@example.com"})
    client.post("/accounts/4/operations", json={"type": "credit", "amount": 200.0})

    # Lista operações
    response = client.get("/accounts/4/operations")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["type"] == "credit"
    assert data[0]["amount"] == 200.0


def test_list_operations_no_content(client: TestClient) -> None:
    # Cria conta sem operações
    client.put("/accounts", json={"id": 5, "name": "Sara", "email": "sara@example.com"})
    response = client.get("/accounts/5/operations")
    assert response.status_code == 204


def test_list_operations_account_not_found(client: TestClient) -> None:
    response = client.get("/accounts/888/operations")
    assert response.status_code == 404
    assert response.json()["detail"] == "Account not found."
