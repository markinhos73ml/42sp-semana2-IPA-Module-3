import os
from typing import Generator, List, Optional
from fastapi import HTTPException, status
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from models import Account, Operation

# ================== Configuração do Banco ==================
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "pwdNingi123")
DB_NAME = os.getenv("POSTGRES_DB", "ningipoints")
DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")

DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DATABASE_URL, echo=True, future=True)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    class_=Session,
)

# ================== Dependência do FastAPI ==================
def get_db() -> Generator[Session, None, None]:
    """Dependency do FastAPI para fornecer uma sessão de banco."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ================== Account CRUD ==================
def create_account(db: Session, account_id: int, name: str, email: str) -> Account:
    """Cria uma nova conta. Retorna 409 se já existir."""
    existing: Optional[Account] = db.query(Account).filter(Account.id == account_id).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Account already exists.")
    
    new_account = Account(id=account_id, name=name, email=email)
    db.add(new_account)
    db.commit()
    db.refresh(new_account)
    return new_account


def list_accounts(db: Session) -> List[Account]:
    """Lista todas as contas no banco."""
    accounts: List[Account] = db.query(Account).all()
    if not accounts:
        raise HTTPException(status_code=status.HTTP_204_NO_CONTENT)
    return accounts


def get_account(db: Session, account_id: int) -> Account:
    """Retorna uma conta pelo ID. 404 se não existir."""
    account: Optional[Account] = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found.")
    return account


def delete_account(db: Session, account_id: int) -> None:
    """Deleta uma conta e todas as operações associadas. Retorna 404 se não existir."""
    account: Optional[Account] = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found.")
    
    # Deleta operações
    db.query(Operation).filter(Operation.account_id == account.id).delete()
    
    # Deleta conta
    db.delete(account)
    db.commit()


# ================== Operation CRUD ==================
def create_operation(db: Session, account_id: int, type: str, amount: float) -> Operation:
    """Cria uma operação para uma conta. Retorna 404 se a conta não existir."""
    account: Optional[Account] = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found.")
    
    new_operation = Operation(account_id=account_id, operation=type, amount=amount)
    db.add(new_operation)
    db.commit()
    db.refresh(new_operation)
    return new_operation


def list_operations(db: Session, account_id: int) -> List[Operation]:
    """Lista todas as operações de uma conta. Retorna 204 se não existirem."""
    account: Optional[Account] = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found.")
    
    operations: List[Operation] = db.query(Operation).filter(Operation.account_id == account_id).all()
    if not operations:
        raise HTTPException(status_code=status.HTTP_204_NO_CONTENT)
    
    return operations
