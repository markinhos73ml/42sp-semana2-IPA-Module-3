from __future__ import annotations
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db, engine, create_account, list_accounts, get_account
from models import Base, Operation, Account
from schemas import AccountCreate, AccountResponse, OperationCreate, OperationResponse

app = FastAPI()

# Cria as tabelas no banco (apenas para desenvolvimento/testes)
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
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Account already exists."
        )

    return AccountResponse.model_validate(db_account)


@app.get(
    "/accounts",
    response_model=List[AccountResponse],
    status_code=status.HTTP_200_OK,
)
def api_list_accounts(db: Session = Depends(get_db)) -> List[AccountResponse]:
    accounts = list_accounts(db)
    return [AccountResponse.model_validate(acc) for acc in accounts]


# @app.get("/accounts/{account_id}", response_model=AccountResponse)
# def api_get_account(account_id: int, db: Session = Depends(get_db)) -> AccountResponse:
#     account = get_account(db, account_id)
#     if not account:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND, detail="Account not found."
#         )
#     return AccountResponse.model_validate(account)


# @app.get("/accounts/{account_id}", response_model=AccountResponse)
# def api_get_account(account_id: int, db: Session = Depends(get_db)) -> AccountResponse:
#     account = get_account(db, account_id)
#     if not account:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND, detail="Account not found."
#         )

#     # Busca as operações da conta
#     operations = db.query(Operation).filter(Operation.account_id == account.id).all()
#     operations_response = [OperationResponse.model_validate(op) for op in operations]

#     account_response = AccountResponse.model_validate(account)
#     account_response.operations = operations_response

#     return account_response


@app.get("/accounts/{account_id}", response_model=AccountResponse)
def api_get_account(account_id: int, db: Session = Depends(get_db)) -> AccountResponse:
    account = get_account(db, account_id)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Account not found."
        )

    # Busca as operações da conta
    operations = db.query(Operation).filter(Operation.account_id == account.id).all()
    operations_response = [OperationResponse.model_validate(op) for op in operations]

    # Cria AccountResponse incluindo operações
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
        operation=operation.type,  # atributo interno do SQLAlchemy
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

    operations: List[Operation] = (
        db.query(Operation).filter(Operation.account_id == account.id).all()
    )
    if not operations:
        raise HTTPException(status_code=status.HTTP_204_NO_CONTENT)

    return [OperationResponse.model_validate(op) for op in operations]


# ================== Delete Account ==================
@app.delete("/accounts/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(account_id: int, db: Session = Depends(get_db)) -> None:
    # Busca a conta
    account = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Account not found."
        )

    # Deleta todas as operações da conta
    db.query(Operation).filter(Operation.account_id == account.id).delete()

    # Deleta a conta
    db.delete(account)
    db.commit()

    return None  # 204 No Content não retorna body
