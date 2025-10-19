# Simple E-Commerce API

A basic e-commerce backend built with **FastAPI**, **SQLAlchemy**, and **JWT authentication**.

---

## Features

- User registration and login with JWT
- CRUD operations for:
  - Users
  - Products
  - Categories
  - Carts and Cart Items
  - Orders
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

Get all users: GET /users/ (Protected)

Create user: POST /users/ (Protected)

Delete user: DELETE /users/{user_id} (Protected)

### Products

Get all products: GET /products/ (Protected)

Create product: POST /products/ (Protected)

### Categories

Get all categories: GET /categories/ (Protected)

Create category: POST /categories/ (Protected)

### Carts

Get all carts: GET /carts/ (Protected)

Create cart: POST /carts/ (Protected)

Add item to cart: POST /carts/items/ (Protected)

Get items in cart: GET /carts/{cart_id}/items (Protected)

### Orders

Get all orders: GET /orders/ (Protected)

Create order: POST /orders/ (Protected)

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

