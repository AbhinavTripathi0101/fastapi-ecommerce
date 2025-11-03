
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import crud, schemas
from app.database import SessionLocal
from app.auth import get_current_user,get_current_admin,hash_password
from fastapi import status
from app import crud, schemas, models

router = APIRouter(prefix="/users", tags=["Users"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=schemas.User,status_code=status.HTTP_201_CREATED)
def create_user(
    user: schemas.UserCreate, 
    db: Session = Depends(get_db), 
    current_admin: schemas.User = Depends(get_current_admin) # Restricted to Admin
):
    # Check if user already exists
    existing = db.query(models.User).filter(models.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    #  HASH THE PASSWORD BEFORE CREATING THE USER
    hashed_pw = hash_password(user.password)
    
    # Create a new UserCreate schema object with the hashed password
    user_data = user.model_dump()
    user_data['password'] = hashed_pw
    
    return crud.create_user(db, schemas.UserCreate(**user_data))

@router.get("/", response_model=list[schemas.User])
def read_users(
    db: Session = Depends(get_db), 
    current_admin: schemas.User = Depends(get_current_admin),skip: int = 0,limit: int = 100 #  Restricted to Admin
):
    return crud.get_users(db,skip=skip, limit=limit)

@router.delete("/{user_id}")
def delete_user(
    user_id: int, 
    db: Session = Depends(get_db), 
    current_admin: schemas.User = Depends(get_current_admin) #  Restricted to Admin
):
    if not crud.delete_user(db, user_id):
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}
