from __future__ import annotations
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db, engine, create_account, list_accounts, get_account
from models import Base, Account, Operation
from schemas import (
    AccountCreate,
    AccountResponse,
    OperationCreate,
    OperationResponse,
)

app = FastAPI()

# Cria as tabelas no banco (apenas para desenvolvimento/testes)
Base.metadata.create_all(bind=engine)


# ================== Accounts ==================
@app.put(
    "/accounts",
    response_model=AccountResponse,
    status_code=status.HTTP_201_CREATED,
)
def api_create_account(account: AccountCreate, db: Session = Depends(get_db)) -> Account:
    return create_account(db, account.id, account.name, account.email)


@app.get(
    "/accounts",
    response_model=List[AccountResponse],
    status_code=status.HTTP_200_OK,
)
def api_list_accounts(db: Session = Depends(get_db)) -> List[Account]:
    return list_accounts(db)


@app.get("/accounts/{account_id}", response_model=AccountResponse)
def api_get_account(account_id: int, db: Session = Depends(get_db)) -> Account:
    return get_account(db, account_id)


# ================== Operations ==================
@app.post(
    "/accounts/{account_id}/operations",
    response_model=OperationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_operation_for_account(
    account_id: int,
    operation: OperationCreate,
    db: Session = Depends(get_db),
) -> Operation:
    account = get_account(db, account_id)  # Retorna 404 se não existir

    new_operation = Operation(
        type=operation.type,
        amount=operation.amount,
        account_id=account.id,
    )
    db.add(new_operation)
    db.commit()
    db.refresh(new_operation)
    return new_operation


@app.get(
    "/accounts/{account_id}/operations",
    response_model=List[OperationResponse],
)
def list_operations_for_account(
    account_id: int,
    db: Session = Depends(get_db),
) -> List[Operation]:
    account = get_account(db, account_id)  # Retorna 404 se não existir

    operations: List[Operation] = db.query(Operation).filter(Operation.account_id == account.id).all()
    if not operations:
        raise HTTPException(status_code=status.HTTP_204_NO_CONTENT)
    return operations
