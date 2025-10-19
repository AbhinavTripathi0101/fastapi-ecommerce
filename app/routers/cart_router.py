'''
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app import crud, schemas
from app.database import SessionLocal

router = APIRouter(prefix="/carts", tags=["Carts"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=schemas.Cart)
def create_cart(cart: schemas.CartCreate, db: Session = Depends(get_db)):
    return crud.create_cart(db, cart)

@router.get("/", response_model=list[schemas.Cart])
def read_carts(db: Session = Depends(get_db)):
    return crud.get_carts(db)

# ✅ NEW: Add item to cart
@router.post("/items/", response_model=schemas.CartItem)
def add_cart_item(item: schemas.CartItemCreate, db: Session = Depends(get_db)):
    return crud.create_cart_item(db, item)

# ✅ NEW: Get all items for a specific cart
@router.get("/{cart_id}/items", response_model=list[schemas.CartItem])
def get_cart_items(cart_id: int, db: Session = Depends(get_db)):
    return crud.get_cart_items_by_cart(db, cart_id)
'''
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app import crud, schemas
from app.database import SessionLocal
from app.auth import get_current_user

router = APIRouter(prefix="/carts", tags=["Carts"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=schemas.Cart)
def create_cart(cart: schemas.CartCreate, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    return crud.create_cart(db, cart)

@router.get("/", response_model=list[schemas.Cart])
def read_carts(db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    return crud.get_carts(db)

@router.post("/items/", response_model=schemas.CartItem)
def add_cart_item(item: schemas.CartItemCreate, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    return crud.create_cart_item(db, item)

@router.get("/{cart_id}/items", response_model=list[schemas.CartItem])
def get_cart_items(cart_id: int, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    return crud.get_cart_items_by_cart(db, cart_id)

