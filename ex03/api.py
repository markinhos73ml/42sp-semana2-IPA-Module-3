from __future__ import annotations
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db, engine
from models import Base, Account
from schemas import AccountCreate, AccountResponse

app = FastAPI()

# Cria as tabelas no banco (apenas para desenvolvimento/testes)
Base.metadata.create_all(bind=engine)


# ================== CRUD ==================
@app.put(
    "/accounts", response_model=AccountResponse, status_code=status.HTTP_201_CREATED
)
def create_account(account: AccountCreate, db: Session = Depends(get_db)) -> Account:
    existing = db.query(Account).filter(Account.id == account.id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Account already exists."
        )
    new_account = Account(id=account.id, name=account.name, email=account.email)
    db.add(new_account)
    db.commit()
    db.refresh(new_account)
    return new_account


@app.get("/accounts", response_model=List[AccountResponse], status_code=status.HTTP_200_OK)
def list_accounts(db: Session = Depends(get_db)) -> List[Account]:
    accounts = db.query(Account).all()
    if not accounts:
        raise HTTPException(status_code=status.HTTP_204_NO_CONTENT)
    return accounts


@app.get("/accounts/{account_id}", response_model=AccountResponse)
def get_account(account_id: int, db: Session = Depends(get_db)) -> Account:
    account = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return account
