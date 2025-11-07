import os
import time
from typing import Generator, List, Optional
from fastapi import HTTPException, status
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import OperationalError

from models import Account, Operation

# ================== Configuração do Banco ==================
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
DB_NAME = os.getenv("DB_DB", "ningi_db")

DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# ================== Função para aguardar o Postgres ==================
def wait_for_postgres(retries: int = 10, delay: float = 2.0):
    """Tenta se conectar ao banco até conseguir ou atingir número de tentativas."""
    for i in range(retries):
        try:
            engine = create_engine(DATABASE_URL)
            conn = engine.connect()
            conn.close()
            print("Banco pronto! Conexão testada com sucesso.")
            return
        except OperationalError:
            print(f"Aguardando o Postgres ({i+1}/{retries})...")
            time.sleep(delay)
    raise RuntimeError("Não foi possível conectar ao Postgres!")

# Aguarda antes de criar o engine
wait_for_postgres()

# ================== Engine e Session ==================
engine = create_engine(DATABASE_URL, echo=True, future=True)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    class_=Session,
)

# ================== Criação das tabelas ==================
from models import Base
Base.metadata.create_all(bind=engine)

# ================== Dependência do FastAPI ==================
def get_db() -> Generator[Session, None, None]:
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ================== Account CRUD ==================
def create_account(db: Session, account_id: int, name: str, email: str) -> Account:
    existing: Optional[Account] = db.query(Account).filter(Account.id == account_id).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Account already exists.")
    new_account = Account(id=account_id, name=name, email=email)
    db.add(new_account)
    db.commit()
    db.refresh(new_account)
    return new_account

def list_accounts(db: Session) -> List[Account]:
    accounts: List[Account] = db.query(Account).all()
    if not accounts:
        raise HTTPException(status_code=status.HTTP_204_NO_CONTENT)
    return accounts

def get_account(db: Session, account_id: int) -> Account:
    account: Optional[Account] = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found.")
    return account

def delete_account(db: Session, account_id: int) -> None:
    account: Optional[Account] = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found.")
    db.query(Operation).filter(Operation.account_id == account.id).delete()
    db.delete(account)
    db.commit()

# ================== Operation CRUD ==================
def create_operation(db: Session, account_id: int, type: str, amount: float) -> Operation:
    account: Optional[Account] = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found.")
    new_operation = Operation(account_id=account_id, operation=type, amount=amount)
    db.add(new_operation)
    db.commit()
    db.refresh(new_operation)
    return new_operation

def list_operations(db: Session, account_id: int) -> List[Operation]:
    account: Optional[Account] = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found.")
    operations: List[Operation] = db.query(Operation).filter(Operation.account_id == account_id).all()
    if not operations:
        raise HTTPException(status_code=status.HTTP_204_NO_CONTENT)
    return operations
