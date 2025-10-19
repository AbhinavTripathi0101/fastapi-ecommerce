from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

# ========================= USER ================================

class UserBase(BaseModel):
    name: str
    email: str


class UserCreate(UserBase):
    password: str  # ✅ changed from password_hash to password

class User(UserBase):
    user_id: int
    created_at: datetime

    class Config:
        orm_mode = True



# ========================= ADMIN ===============================


class AdminBase(BaseModel):
    name: str
    email: str
    role: Optional[str] = None

class AdminCreate(AdminBase):
    pass

class Admin(AdminBase):
    admin_id: int
    created_at: datetime

    class Config:
        orm_mode = True



# ========================= CATEGORY ============================

class CategoryBase(BaseModel):
    name: str
    description: Optional[str] = None
    parent_id: Optional[int] = None

class CategoryCreate(CategoryBase):
    pass

class Category(CategoryBase):
    category_id: int
    created_at: datetime

    class Config:
        orm_mode = True


# ========================= PRODUCT =============================

class ProductBase(BaseModel):
    sku: Optional[str] = None
    name: str
    price: float
    stock: int
    category_id: Optional[int] = None

class ProductCreate(ProductBase):
    pass

class Product(ProductBase):
    product_id: int

    class Config:
        orm_mode = True



# ========================= CART ================================

class CartBase(BaseModel):
    user_id: int
    status: Optional[str] = "active"

class CartCreate(CartBase):
    pass

class Cart(CartBase):
    cart_id: int
    updated_at: datetime

    class Config:
        orm_mode = True



# ========================= CART ITEM ===========================

class CartItemBase(BaseModel):
    cart_id: int
    product_id: int
    quantity: int
    unit_price: float

class CartItemCreate(CartItemBase):
    pass

class CartItem(CartItemBase):
    cart_item_id: int

    class Config:
        orm_mode = True



# ========================= ORDER ===============================


class OrderBase(BaseModel):
    user_id: int
    total_amount: float
    status: Optional[str] = "pending"

class OrderCreate(OrderBase):
    pass

class Order(OrderBase):
    order_id: int
    order_date: datetime

    class Config:
        orm_mode = True
