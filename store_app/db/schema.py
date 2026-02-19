from pydantic import BaseModel, EmailStr
from typing import Optional, List
from .models import STATUS_CHOICES
from datetime import datetime


class UserProfileSchema(BaseModel):
    first_name: str
    last_name: str
    username: str
    email: EmailStr
    age: Optional[int] = None
    phone_number: Optional[str]
    status: STATUS_CHOICES
    created_date: datetime
    password: str

    class Config:
        from_attributes = True


class CategorySchema(BaseModel):
    id: int
    category_name: str

    class Config:
        from_attributes = True


class ProductGetSchema(BaseModel):
    category_id: int
    product_name: str
    owner_id:int
    article_number: int
    description: str
    product_type:bool
    product_video: Optional[str]
    price: float



    class Config:
        from_attributes = True


class ProductCreateSchema( BaseModel ):
    id: int
    category_id: int
    product_name: str
    owner_id: int
    article_number: int
    description: str
    product_type: bool
    product_video: Optional[str]
    price: float
    created_date: datetime

    class Config:
        from_attributes = True


class ReviewSchema(BaseModel):
    id: int
    author_id: int
    product_id: int
    comment: str
    stars: int
    created_date: datetime


    class Config:
        from_attributes = True


class CartItemSchema(BaseModel):
    product_id: int
    quantity: int

    class Config:
        from_attributes = True


class CartSchema(BaseModel):
    id: int
    user_id: int
    items: List[CartItemSchema] = []
    total_price: float

    class Config:
        from_attributes = True

class CartCreateSchema(BaseModel):
    product_id: int

    class Config:
        from_attributes = True
