from typing import List, Tuple
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from fastapi import HTTPException, status

from models import Base, Account, Operation

# banco em memória para testes
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# criar todas as tabelas
Base.metadata.create_all(bind=engine)

# ================== CRUD ==================

def create_account(db: Session, account_id: int, name: str, email: str) -> Account:
    existing = db.query(Account).filter(Account.id == account_id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Account already exists."
        )
    new_account = Account(id=account_id, name=name, email=email)
    db.add(new_account)
    db.commit()
    db.refresh(new_account)
    return new_account

def list_accounts(db: Session) -> List[Account]:
    accounts = db.query(Account).all()
    if not accounts:
        raise HTTPException(status_code=status.HTTP_204_NO_CONTENT)
    return accounts

def get_account(db: Session, account_id: int) -> Account:
    account = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return account
