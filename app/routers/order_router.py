from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app import crud, schemas
from app.database import SessionLocal
from app.auth import get_current_user

router = APIRouter(prefix="/orders", tags=["Orders"])


#  Database Dependency

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#  READ ORDERS 

@router.get("/", response_model=list[schemas.Order])
def read_orders(
    db: Session = Depends(get_db),
    current_user: schemas.User = Depends(get_current_user),
):
    
    #Retrieve all orders belonging to the current authenticated user.
    return crud.get_orders(db, user_id=current_user.user_id)


#  ORDER ITEMS

@router.get("/{order_id}/items", response_model=list[schemas.OrderItem])
def get_order_items(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: schemas.User = Depends(get_current_user),
):
    
    #Retrieve all items for a specific order.
    return crud.get_order_items_by_order(db, order_id)


#  DIRECT CREATE ORDER

@router.post("/create", response_model=schemas.Order, status_code=status.HTTP_201_CREATED)
def direct_create_order(
    order_data: schemas.DirectOrderCreate, 
    db: Session = Depends(get_db),
    current_user: schemas.User = Depends(get_current_user),
):
    
    #Creates an order directly using a list of items and quantities provided 
    #in the request body, bypassing the cart entirely.
    db_order = crud.create_direct_order(
        db, 
        user_id=current_user.user_id, 
        order_data=order_data
    )

    if db_order is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order must contain at least one item."
        )

    return db_order