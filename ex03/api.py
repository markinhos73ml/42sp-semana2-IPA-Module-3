from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from typing import List

from database import SessionLocal, create_account, list_accounts, get_account
from schemas import AccountCreate, AccountResponse

app = FastAPI()

# Dependência para obter sessão do banco
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.put("/accounts", response_model=AccountResponse, status_code=201)
def api_create_account(account: AccountCreate, db: Session = Depends(get_db)):
    return create_account(db, account.id, account.name, account.email)

@app.get("/accounts", response_model=List[AccountResponse])
def api_list_accounts(db: Session = Depends(get_db)):
    return list_accounts(db)

@app.get("/accounts/{account_id}", response_model=AccountResponse)
def api_get_account(account_id: int, db: Session = Depends(get_db)):
    return get_account(db, account_id)
