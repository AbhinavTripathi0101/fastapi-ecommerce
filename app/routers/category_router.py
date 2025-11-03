
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app import crud, schemas
from app.database import SessionLocal
from app.auth import get_current_user,get_current_admin
from fastapi import HTTPException, status

router = APIRouter(prefix="/categories", tags=["Categories"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=schemas.Category)
def create_category(
    category: schemas.CategoryCreate, 
    db: Session = Depends(get_db), 
    current_admin: schemas.User = Depends(get_current_admin) #  Restricted to Admin
):
    return crud.create_category(db, category)

@router.get("/", response_model=list[schemas.Category])
def read_categories(
    db: Session = Depends(get_db), 
    current_user: schemas.User = Depends(get_current_user) #  Restricted to logged-in User/Admin
):
    # Reading categories can be open to all logged-in users (users and admins)
    return crud.get_categories(db)

@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category_by_id(
    category_id: int,
    db: Session = Depends(get_db),
    current_admin: schemas.Admin = Depends(get_current_admin)  #restricted to Admin
):
    #Deletes a category by ID (Admin access only).
    db_category = crud.delete_category(db, category_id)
    if db_category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found."
        )
    
    return