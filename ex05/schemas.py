from typing import List
from pydantic import BaseModel, ConfigDict, Field
from models import OperationType


# ================== Accounts ==================
class AccountCreate(BaseModel):
    id: int
    name: str
    email: str

    model_config = ConfigDict(from_attributes=True)


# ================== Operations ==================
class OperationCreate(BaseModel):
    type: OperationType
    amount: float

    model_config = ConfigDict(from_attributes=True)


class OperationResponse(BaseModel):
    id: int
    type: OperationType = Field(alias="operation")  # aqui está o alias
    amount: float

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,  # permite usar alias no model_validate
    )


class AccountResponse(BaseModel):
    id: int
    name: str
    email: str
    operations: List[OperationResponse] = []  # <-- adiciona operações

    model_config = ConfigDict(from_attributes=True)


