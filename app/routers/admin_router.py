from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app import crud, models, schemas
from app.database import SessionLocal
from app.auth import get_current_admin 

router = APIRouter(prefix="/admins", tags=["Admins"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
#uncomment  the down code for creating the first admin and comment it after that       
'''
#  TEMPORARY BOOTSTRAP ENDPOINT - DELETE AFTER INITIAL SETUP 
# This endpoint is UNGUARDED and designed ONLY to create the very first admin entry.
@router.post("/bootstrap", response_model=schemas.Admin, status_code=status.HTTP_201_CREATED)
def bootstrap_admin(
    admin: schemas.AdminCreate, 
    db: Session = Depends(get_db)
):
    # Security Check: Ensure this is the first admin being created
    if db.query(models.Admin).count() > 0:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Cannot use bootstrap endpoint. An Admin already exists. Use the secured /admins/ endpoint."
        )
    
    # 1. Check if a corresponding User account exists
    user_exists = db.query(models.User).filter(models.User.email == admin.email).first()
    if not user_exists:
        raise HTTPException(
            status_code=400, 
            detail="User account must be registered first via /auth/register."
        )

    # 2. Create the Admin record. role and created_at will be set correctly.
    db_admin = models.Admin(name=admin.name, email=admin.email, role=admin.role)
    db.add(db_admin)
    db.commit()
    db.refresh(db_admin)
    return db_admin

'''

# SECURED ENDPOINT: For creating subsequent Admins (Requires Admin token)
@router.post("/", response_model=schemas.Admin)
def create_admin(
    admin: schemas.AdminCreate, 
    db: Session = Depends(get_db),
    current_admin: schemas.User = Depends(get_current_admin) # Requires existing Admin token
):
    #  Check if a corresponding User account exists
    user_exists = db.query(models.User).filter(models.User.email == admin.email).first()
    if not user_exists:
        raise HTTPException(
            status_code=400, 
            detail="User account must be registered first via /auth/register."
        )

    #  Check if the Admin already exists
    admin_exists = db.query(models.Admin).filter(models.Admin.email == admin.email).first()
    if admin_exists:
        raise HTTPException(status_code=400, detail="This user is already an Admin.")

    #  Create the Admin record
    db_admin = models.Admin(name=admin.name, email=admin.email, role=admin.role)
    db.add(db_admin)
    db.commit()
    db.refresh(db_admin)
    return db_admin

# Endpoint to read all Admins (restricted)
@router.get("/", response_model=list[schemas.Admin])
def read_admins(
    db: Session = Depends(get_db), 
    current_admin: schemas.User = Depends(get_current_admin)
):
    return db.query(models.Admin).all()
