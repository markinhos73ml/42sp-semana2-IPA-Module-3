from __future__ import annotations
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import Base, Account, ACCOUNTS
from schemas import AccountCreate, AccountResponse, Account
from database import engine

app = FastAPI()

# Cria as tabelas (somente para desenvolvimento)
Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.put(
    "/accounts", response_model=AccountResponse, status_code=status.HTTP_201_CREATED
)
def create_account(account: AccountCreate, db: Session = Depends(get_db)):
    # Verifica se já existe conta com o mesmo id
    existing = db.query(Account).filter(Account.id == account.id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Account already exists."
        )

    new_account = Account(id=account.id, name=account.name, email=account.email)
    db.add(new_account)
    db.commit()
    db.refresh(new_account)
    return new_account


@app.get("/accounts", response_model=List[Account], status_code=status.HTTP_200_OK)
def list_accounts() -> List[Account]:
    """Lista todas as contas (sem operações)."""
    if not ACCOUNTS:
        # Nenhuma conta encontrada
        raise HTTPException(status_code=status.HTTP_204_NO_CONTENT)
    # Retorna contas sem operações
    return [
        Account(id=a["id"], name=a["name"], balance=a["balance"], operations=[])
        for a in ACCOUNTS
    ]


@app.get("/accounts/{account_id}", response_model=Account)
def get_account(account_id: int) -> Account:
    """Exibe os dados de uma conta e suas operações."""
    for acc in ACCOUNTS:
        if acc["id"] == account_id:
            return Account(**acc)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
