
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app import crud, schemas
from app.database import SessionLocal
from app.auth import get_current_user
from fastapi import HTTPException, status
from app import models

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

'''
@router.get("/", response_model=list[schemas.Cart])
def read_carts(db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    return crud.get_carts(db)
'''

@router.get("/", response_model=list[schemas.Cart])
def read_carts(db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    #Retrieve ONLY the carts belonging to the current authenticated user.
    # Calls a new CRUD function to filter by user_id
    return crud.get_carts_by_user_id(db, user_id=current_user.user_id)

@router.post("/items/", response_model=schemas.CartItem)
def add_cart_item(item: schemas.CartItemCreate, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    return crud.create_cart_item(db, item)

'''
@router.get("/{cart_id}/items", response_model=list[schemas.CartItem])
def get_cart_items(cart_id: int, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    return crud.get_cart_items_by_cart(db, cart_id)
'''

@router.get("/{cart_id}/items", response_model=list[schemas.CartItem])
def get_cart_items(cart_id: int, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    """
    Retrieve items for a specific cart, but first ensures the cart belongs to the user.
    """
    # Authorization Check: Verify ownership of the cart
    cart = crud.get_cart(db, cart_id=cart_id) 
    
    if not cart or cart.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Cart not found or access denied."
        )

    return crud.get_cart_items_by_cart(db, cart_id)

@router.delete("/items/{cart_item_id}", status_code=status.HTTP_204_NO_CONTENT) # delete specific cart item
def remove_cart_item(
    cart_item_id: int, 
    db: Session = Depends(get_db), 
    current_user: schemas.User = Depends(get_current_user)
):
    # Authorization Check: Fetch the item and verify ownership
    item_to_delete = db.query(models.CartItem).filter(
        models.CartItem.cart_item_id == cart_item_id
    ).join(models.Cart).filter(
        models.Cart.user_id == current_user.user_id,
        models.Cart.status == "active"
    ).first()

    if not item_to_delete:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found or you do not have permission to delete it."
        )

    crud.delete_cart_item(db, cart_item_id)
    return    

@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)  #delete entire cart
def clear_cart(
    db: Session = Depends(get_db), 
    current_user: schemas.User = Depends(get_current_user)
):
    """
    Deletes the current authenticated user's active cart and all its contents.
    """
    db_cart = crud.delete_cart_by_user(db, current_user.user_id)
    
    if db_cart is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active cart found to clear."
        )
    return