from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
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


# Teste: criação bem-sucedida de conta
def test_create_account_success(client: TestClient) -> None:
    payload = {"id": 1, "name": "John Doe", "email": "john@example.com"}
    response = client.put("/accounts", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["name"] == "John Doe"
    assert data["email"] == "john@example.com"


# Teste: conflito ao tentar criar conta com mesmo id
def test_create_account_conflict(client: TestClient) -> None:
    payload = {"id": 2, "name": "Jane Doe", "email": "jane@example.com"}

    # Cria a primeira conta
    client.put("/accounts", json=payload)

    # Tenta criar novamente com o mesmo id
    response = client.put("/accounts", json=payload)

    assert response.status_code == 409
    assert response.json()["detail"] == "Account already exists."
