import pytest
from fastapi.testclient import TestClient
from api import app
from database import Base, engine, SessionLocal

client = TestClient(app)

# recriar todas as tabelas antes de cada teste
@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def test_create_account_success():
    payload = {"id": 1, "name": "Alice", "email": "alice@test.com"}
    response = client.put("/accounts", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == payload["id"]
    assert data["name"] == payload["name"]

def test_create_account_conflict():
    payload = {"id": 1, "name": "Alice", "email": "alice@test.com"}
    client.put("/accounts", json=payload)
    response = client.put("/accounts", json=payload)
    assert response.status_code == 409

def test_list_accounts_ok():
    payload1 = {"id": 1, "name": "Alice", "email": "alice@test.com"}
    payload2 = {"id": 2, "name": "Bob", "email": "bob@test.com"}
    client.put("/accounts", json=payload1)
    client.put("/accounts", json=payload2)
    response = client.get("/accounts")
    assert response.status_code == 200
    assert len(response.json()) == 2

def test_list_accounts_no_content():
    response = client.get("/accounts")
    assert response.status_code == 204

def test_get_account_ok():
    payload = {"id": 1, "name": "Alice", "email": "alice@test.com"}
    client.put("/accounts", json=payload)
    response = client.get("/accounts/1")
    assert response.status_code == 200
    assert response.json()["id"] == 1

def test_get_account_not_found():
    response = client.get("/accounts/999")
    assert response.status_code == 404
