# Simple E-Commerce API

A basic e-commerce backend built with **FastAPI**, **SQLAlchemy**, and **JWT authentication**. with Admin integration

---

## Features

- User/Admin registration and login with JWT
- CRUD operations for:
  - Users
  - Products
  - Categories
  - Carts and Cart Items
  - Orders and Order_items
- Authentication-protected routes using JWT
- Passwords hashed securely using `pbkdf2_sha256`

---

## Installation

1. Clone the repository:

```bash
git clone <your-repo-url>
cd <project-folder>

```

## Create a virtual environment and activate it:
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

## Install dependencies:
pip install -r requirements.txt

## Run the FastAPI server:
uvicorn app.main:app --reload

## API Endpoints
Authentication

## Authorization

![Authentication Flow](images/auth.png)

### Register: POST /auth/register
Body:
{
  "name": "Your Name",
  "email": "you@example.com",
  "password": "yourpassword"
}

### Login: POST /auth/login
Form data:
username: your email
password: your password

### Users

Get all users: GET /users/ (Protected-Admin access)

Create user: POST /users/ (Protected-Admin access)

Delete user: DELETE /users/{user_id} (Protected-Admin access)

### Products

Get all products: GET /products/ (all user/admin)

Create product: POST /products/ (Protected-only admin)

Delete product by admin

### Categories

Get all categories: GET /categories/ (all user/admin)

Create category: POST /categories/ (Protected-only admin)

Delete category by admin

### Carts

Get all carts: GET /carts/ (Protected-by user_id)

Create cart: POST /carts/ (all)

Delete active cart for the particular user

Add item to cart: POST /carts/items/ (Protected-by user_id)

Get items in cart: GET /carts/{cart_id}/items (Protected-by cart_id)

Delete cart_items by cart_items_id

### Orders

Get all orders: GET /orders/ (Protected-by user_id)
Get order_items :GET/orders/{order_id}/items
Create order: POST /orders/create (Protected-by user_id)

### Admins
GET admins (Protected-by admin)
POST admin (Protected- by admin)

## Dependencies
fastapi==0.115.2
uvicorn[standard]==0.32.0
SQLAlchemy==2.0.36
psycopg2-binary==2.9.10
alembic==1.14.0
pydantic==2.9.2
pydantic-core==2.23.4
python-dotenv==1.0.1(optional)
python-jose[cryptography] #new for auth
passlib[pbkdf2_sha256]
python-multipart

### Additionals(Admin)

First register user then create first admin by boostrap(remove afterward) or by removing the protected(get_current_admin) from the Post_admin

Then create the second admin by create admin post  