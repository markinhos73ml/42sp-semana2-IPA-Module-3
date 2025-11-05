from pydantic import BaseModel, EmailStr, ConfigDict


class AccountCreate(BaseModel):
    id: int
    name: str
    email: EmailStr


class AccountResponse(BaseModel):
    id: int
    name: str
    email: EmailStr

    # Novo formato compatível com Pydantic v2
    model_config = ConfigDict(from_attributes=True)
