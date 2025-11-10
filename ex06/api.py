from __future__ import annotations
from typing import List

from fastapi import FastAPI, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session

from database import get_db, engine, create_account, list_accounts, get_account
from models import Base, Operation, Account
from schemas import (
    AccountCreate,
    AccountResponse,
    OperationCreate,
    OperationResponse,
)

app = FastAPI()

# ================== Inicialização do banco ==================
Base.metadata.create_all(bind=engine)

# ================== Accounts ==================
@app.put(
    "/accounts",
    response_model=AccountResponse,
    status_code=status.HTTP_201_CREATED,
)
def api_create_account(
    account: AccountCreate, db: Session = Depends(get_db)
) -> AccountResponse:
    try:
        db_account = create_account(db, account.id, account.name, account.email)
    except HTTPException:
        # já tratado em create_account()
        raise
    return AccountResponse.model_validate(db_account)


@app.get(
    "/accounts",
    response_model=List[AccountResponse],
    status_code=status.HTTP_200_OK,
)
def api_list_accounts(db: Session = Depends(get_db)) -> List[AccountResponse]:
    accounts = list_accounts(db)
    return [AccountResponse.model_validate(acc) for acc in accounts]


@app.get("/accounts/{account_id}", response_model=AccountResponse)
def api_get_account(
    account_id: int, db: Session = Depends(get_db)
) -> AccountResponse:
    account = get_account(db, account_id)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Account not found."
        )

    operations = db.query(Operation).filter(Operation.account_id == account.id).all()
    operations_response = [
        OperationResponse.model_validate(op) for op in operations
    ]

    account_response = AccountResponse.model_validate(
        {**account.__dict__, "operations": operations_response}
    )
    return account_response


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
) -> OperationResponse:
    account = get_account(db, account_id)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Account not found."
        )

    new_operation = Operation(
        operation=operation.type,
        amount=operation.amount,
        account_id=account.id,
    )
    db.add(new_operation)
    db.commit()
    db.refresh(new_operation)

    return OperationResponse.model_validate(new_operation)


@app.get(
    "/accounts/{account_id}/operations",
    response_model=List[OperationResponse],
)
def list_operations_for_account(
    account_id: int, db: Session = Depends(get_db)
) -> List[OperationResponse]:
    account = get_account(db, account_id)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Account not found."
        )

    operations = db.query(Operation).filter(Operation.account_id == account.id).all()
    if not operations:
        # Sem operações — retorna 204
        raise HTTPException(
            status_code=status.HTTP_204_NO_CONTENT, detail="No operations found."
        )
    return [OperationResponse.model_validate(op) for op in operations]


# ================== Delete Account ==================
@app.delete(
    "/accounts/{account_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_account(
    account_id: int, db: Session = Depends(get_db)
) -> Response:
    account = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Account not found."
        )

    db.query(Operation).filter(Operation.account_id == account.id).delete()
    db.delete(account)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
