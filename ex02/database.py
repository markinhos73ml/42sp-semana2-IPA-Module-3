from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
import os
from dotenv import load_dotenv
from fastapi import HTTPException, status

from models import Account

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:pwdNingi123@localhost:5432/ningipoints",
)

engine = create_engine(DATABASE_URL, echo=True, future=True)

SessionLocal = sessionmaker(
    bind=engine, autoflush=False, autocommit=False, class_=Session
)


def get_db() -> Generator[Session, None, None]:
    """Dependency que gera e fecha uma sessão de banco."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ================== CRUD ==================


def create_account(db: Session, account_id: int, name: str, email: str) -> Account:
    existing = db.query(Account).filter(Account.id == account_id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Account already exists."
        )
    new_account = Account(id=account_id, name=name, email=email)
    db.add(new_account)
    db.commit()
    db.refresh(new_account)
    return new_account


def list_accounts(db: Session):
    accounts = db.query(Account).all()
    if not accounts:
        raise HTTPException(status_code=status.HTTP_204_NO_CONTENT)
    return accounts


def get_account(db: Session, account_id: int):
    account = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return account
