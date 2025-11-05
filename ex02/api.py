from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import Base, Account
from schemas import AccountCreate, AccountResponse
from database import engine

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
