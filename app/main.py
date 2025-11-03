# app/main.py
from fastapi import FastAPI
from app.database import engine
from app import models
from app.routers import (
    user_router, category_router, product_router, cart_router, order_router, auth_router,admin_router
)

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="E-Commerce API with Auth")

# Register routers
app.include_router(auth_router.router)       #  NEW
app.include_router(user_router.router)
app.include_router(category_router.router)
app.include_router(product_router.router)
app.include_router(cart_router.router)
app.include_router(order_router.router)
app.include_router(admin_router.router)