from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker, Session

from api import app
from database import get_db, engine
from models import Base

# ================== Configuração do banco de teste ==================

TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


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
    client.put("/accounts", json=payload)

    response = client.put("/accounts", json=payload)
    assert response.status_code == 409
    assert response.json()["detail"] == "Account already exists."


def test_list_accounts(client: TestClient) -> None:
    client.put(
        "/accounts", json={"id": 3, "name": "Alice", "email": "alice@example.com"}
    )
    response = client.get("/accounts")
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, list)
    assert any(acc["id"] == 3 for acc in data)


def test_get_account_not_found(client: TestClient) -> None:
    response = client.get("/accounts/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Account not found."


# ================== TESTES DE OPERAÇÕES ==================


def test_create_operation_success(client: TestClient) -> None:
    client.put("/accounts", json={"id": 4, "name": "Bob", "email": "bob@example.com"})
    response = client.post(
        "/accounts/4/operations", json={"type": "credit", "amount": 150.0}
    )
    assert response.status_code == 201

    data = response.json()
    assert data["operation"] == "credit"  # alias já exposto no JSON
    assert data["amount"] == 150.0
    assert "id" in data


def test_create_operation_account_not_found(client: TestClient) -> None:
    response = client.post(
        "/accounts/999/operations", json={"type": "debit", "amount": 50.0}
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Account not found."


def test_list_operations_success(client: TestClient) -> None:
    client.put("/accounts", json={"id": 5, "name": "Eve", "email": "eve@example.com"})
    client.post("/accounts/5/operations", json={"type": "credit", "amount": 200.0})

    response = client.get("/accounts/5/operations")
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["operation"] == "credit"
    assert data[0]["amount"] == 200.0


def test_list_operations_no_content(client: TestClient) -> None:
    client.put("/accounts", json={"id": 6, "name": "Sara", "email": "sara@example.com"})
    response = client.get("/accounts/6/operations")
    assert response.status_code == 204


def test_list_operations_account_not_found(client: TestClient) -> None:
    response = client.get("/accounts/888/operations")
    assert response.status_code == 404
    assert response.json()["detail"] == "Account not found."


# ================== TESTES DELETE ==================


def test_delete_account_success(client: TestClient) -> None:
    # Cria conta e operação
    client.put("/accounts", json={"id": 10, "name": "Tom", "email": "tom@example.com"})
    client.post("/accounts/10/operations", json={"type": "debit", "amount": 100.0})

    # Deleta a conta
    response = client.delete("/accounts/10")
    assert response.status_code == 204

    # Verifica que a conta sumiu
    get_resp = client.get("/accounts/10")
    assert get_resp.status_code == 404

    # Verifica que as operações sumiram
    ops_resp = client.get("/accounts/10/operations")
    assert ops_resp.status_code == 404


def test_delete_account_not_found(client: TestClient) -> None:
    response = client.delete("/accounts/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Account not found."
