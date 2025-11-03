from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app import models, schemas, crud


#  Authentication Configuration


SECRET_KEY = "957360ec95893cfd756fccb4848da4e3adae054b6bf9097e5fba6f223bb988ec"  # Change in production
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

#  Using pbkdf2_sha256 to match existing database hashes
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")



#  Database Dependency

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



#  Password Utilities

def hash_password(password: str):
    """Hashes a plain text password."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str):
    """Verifies a plain text password against a hashed one."""
    if not hashed_password:
        return False
    try:
        # Match hash format in the database
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        # Handle invalid hash formats gracefully
        return False



#  JWT Utilities

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    """Creates a JWT access token with an expiration time."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire.timestamp()})  # Use timestamp for JWT 'exp' claim
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)



#  Authentication Helpers

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Extracts and validates the current authenticated user from the JWT."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("user_id")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = crud.get_user(db, user_id=user_id)
    if user is None:
        raise credentials_exception

    return user


# ==============================
# 🛡️ Admin Authentication
# ==============================
def get_current_admin(current_user: schemas.User = Depends(get_current_user)) -> schemas.User:
    """Dependency that ensures the current user has administrator privileges."""
    db = SessionLocal()  # Re-opening DB session (inefficient but isolated)
    try:
        admin = db.query(models.Admin).filter(models.Admin.email == current_user.email).first()
    finally:
        db.close()

    if not admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operation requires administrator privileges",
        )

    return current_user
