from fastapi import FastAPI, Depends, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db, create_account, list_accounts, get_account
from schemas import AccountCreate, AccountResponse

app = FastAPI()


@app.put(
    "/accounts", response_model=AccountResponse, status_code=status.HTTP_201_CREATED
)
def create_account_endpoint(account: AccountCreate, db: Session = Depends(get_db)):
    return create_account(db, account.id, account.name, account.email)


@app.get(
    "/accounts", response_model=List[AccountResponse], status_code=status.HTTP_200_OK
)
def list_accounts_endpoint(db: Session = Depends(get_db)):
    return list_accounts(db)


@app.get("/accounts/{account_id}", response_model=AccountResponse)
def get_account_endpoint(account_id: int, db: Session = Depends(get_db)):
    return get_account(db, account_id)
