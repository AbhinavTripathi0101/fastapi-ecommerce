
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app import crud, schemas
from app.database import SessionLocal
from app.auth import get_current_user,get_current_admin
from fastapi import HTTPException, status

router = APIRouter(prefix="/products", tags=["Products"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=schemas.Product)
def create_product(
    product: schemas.ProductCreate, 
    db: Session = Depends(get_db), 
    current_admin: schemas.User = Depends(get_current_admin) #  Restricted to Admin
):
    return crud.create_product(db, product)

@router.get("/", response_model=list[schemas.Product])
def read_products(
    db: Session = Depends(get_db), skip: int = 0,limit: int = 100,
    #current_user: schemas.User = Depends(get_current_user) #  Restricted to logged-in User/Admin
):
    # Reading products can be open to all logged-in users (users and admins)
    return crud.get_products(db, skip=skip, limit=limit)

@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product_by_id(
    product_id: int,
    db: Session = Depends(get_db),
    # RESTRICTED ACCESS: This dependency ensures only an Admin can call this endpoint
    current_admin: schemas.Admin = Depends(get_current_admin) 
):
    #Deletes a product by ID (Admin access only).
    db_product = crud.delete_product(db, product_id)
    
    if db_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with ID {product_id} not found."
        )
    # Returning 204 No Content is standard for a successful DELETE
    return    