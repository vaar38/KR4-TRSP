from pydantic import BaseModel, Field, EmailStr
from typing import Optional

class ProductCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0)
    count: int = Field(..., ge=0)

class ProductResponse(BaseModel):
    id: int
    title: str
    price: float
    count: int
    description: Optional[str] = None

    class Config:
        from_attributes = True

class User(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    age: int = Field(..., gt=18, lt=150)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=16)
    phone: Optional[str] = "Unknown"

class ErrorResponse(BaseModel):
    status_code: int
    error_type: str
    message: str
    details: Optional[str] = None