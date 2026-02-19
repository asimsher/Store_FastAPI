from passlib.hash import bcrypt
from sqlalchemy import Integer, String, ForeignKey, DateTime, Text, DECIMAL, Enum, Boolean
from sqlalchemy.orm import relationship, Mapped, mapped_column
from datetime import datetime
from typing import Optional, List
from store_app.db.database import Base
from enum import Enum as PyEnum


class STATUS_CHOICES(str, PyEnum):
    gold = 'gold'
    silver = 'silver'
    bronze = 'bronze'
    simple = 'simple'


class UserProfile(Base):
    __tablename__ = 'userprofile'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(32))
    last_name: Mapped[str] = mapped_column(String(32))
    username: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    email: Mapped[str] = mapped_column(String, unique=True)
    age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    phone_number: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    status: Mapped[STATUS_CHOICES] = mapped_column(Enum(STATUS_CHOICES), default=STATUS_CHOICES.simple)
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow())
    password: Mapped[str] = mapped_column(String, nullable=False)
    owner_product: Mapped[List['Product']] = relationship('Product', back_populates='owner', cascade='all, delete-orphan')

    author_review: Mapped[List['Review']] = relationship('Review', back_populates='author', cascade='all, delete-orphan')
    tokens: Mapped[List['RefreshToken']] = relationship('RefreshToken', back_populates='user', cascade='all, delete-orphan')
    cart_user: Mapped['Cart'] = relationship('Cart', back_populates='user', cascade='all, delete-orphan', uselist=False)


    def set_passwords(self, password:str):
        self.password = bcrypt.hash(password)

    def check_password(self, password: str):
        bcrypt.verify(self.password, password)

    def __str__(self):
        return self.username


class RefreshToken(Base):
    __tablename__ = 'refresh_token'
    id: Mapped[int] = mapped_column(autoincrement=True, primary_key=True)
    token: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('userprofile.id'))
    user: Mapped['UserProfile'] = relationship('UserProfile', back_populates='tokens')


class Category(Base):
    __tablename__ = 'category'
    id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
    category_name: Mapped[str] = mapped_column(String(32), unique=True)
    product_category: Mapped[List['Product']] = relationship('Product', back_populates='category',
                                                             cascade='all, delete-orphan')


class Product(Base):
    __tablename__ = 'product'

    id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey('category.id'))
    category: Mapped[Category] = relationship(Category, back_populates='product_category')
    product_name: Mapped[str] = mapped_column(String(64))
    owner_id: Mapped[int] = mapped_column(ForeignKey('userprofile.id'))
    owner: Mapped[UserProfile] = relationship(UserProfile,back_populates='owner_product')
    article_number: Mapped[int] = mapped_column(Integer, unique=True)
    description: Mapped[str] = mapped_column(Text)
    product_type: Mapped[bool] = mapped_column(Boolean)
    product_video: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    price: Mapped[float] = mapped_column(DECIMAL(10,2))
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow())

    product_review: Mapped['Review'] = relationship('Review', back_populates='product',
                                                    cascade='all, delete-orphan')


class Review(Base):
    __tablename__ = 'review'

    id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey('userprofile.id'))
    author: Mapped[UserProfile] = relationship(UserProfile, back_populates='author_review')
    product_id: Mapped[int] = mapped_column(ForeignKey('product.id'))
    product: Mapped[Product] = relationship(Product, back_populates='product_review')
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    stars: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow())

class Cart(Base):
    __tablename__ = 'cart'
    id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('userprofile.id'), unique=True)
    user: Mapped[UserProfile] = relationship(UserProfile, back_populates='cart_user')
    items: Mapped[List['CartItem']] = relationship('CartItem', back_populates='cart',
                                                   cascade='all, delete-orphan')
class CartItem(Base):
    __tablename__ = 'cartitem'

    id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
    cart_id: Mapped[int] = mapped_column(ForeignKey('cart.id'))
    cart: Mapped['Cart'] = relationship(Cart, back_populates='items')
    product_id: Mapped[int] = mapped_column(ForeignKey('product.id'))
    product: Mapped[Product] = relationship(Product)
    quantity: Mapped[int] = mapped_column(Integer, default=1)









