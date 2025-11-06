from pydantic import BaseModel, EmailStr, ConfigDict
from typing import List


class AccountCreate(BaseModel):
    id: int
    name: str
    email: EmailStr


class AccountResponse(BaseModel):
    id: int
    name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class OperationResponse(BaseModel):
    id: int
    type: str
    amount: float

    model_config = ConfigDict(from_attributes=True)


class AccountWithOperations(AccountResponse):
    operations: List[OperationResponse] = []
