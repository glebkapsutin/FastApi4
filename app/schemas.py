from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, conint, constr


class ProductBase(BaseModel):
    title: str
    price: float
    count: int
    description: str


class ProductCreate(ProductBase):
    pass


class ProductRead(ProductBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ValidationUserPayload(BaseModel):
    username: str
    age: conint(gt=18)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = 'Unknown'


class MemoryUserIn(BaseModel):
    username: str
    age: int


class MemoryUserOut(BaseModel):
    id: int
    username: str
    age: int


class ErrorResponse(BaseModel):
    error_code: str
    message: str


class ValidationErrorResponse(BaseModel):
    error_code: str
    message: str
    details: list[dict]
