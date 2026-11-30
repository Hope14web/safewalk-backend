from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.security import get_password_hash, verify_password
from app.auth_utils import create_access_token

router = APIRouter(
  prefix="/api/auth",
  tags=["Authentication"]
)

@router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):

  db_user = db.query(models.User).filter(models.User.email == user.email).first()
  if db_user:
     raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Email already registered"
     )

  hashed_password = get_password_hash(user.password)
 
  new_user = models.User(
    email=user.email,
    password_hash=hashed_password
  )

  db.add(new_user)
  db.commit()
  db.refresh(new_user)

  return new_user

@router.post("/login")
def login(user_credentials: schemas.UserLogin, db: Session = Depends(get_db)):

  user = db.query(models.User).filter(models.User.email == user_credentials.email).first()

  if not user:
     raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Invalid Credentials"
     )

  if not verify_password(user_credentials.password, user.password_hash):
     raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Invalid Credentials"
     )

  access_token = create_access_token(data={"sub":str(user.id)})

  return {"access_token": access_token, "token_type":"bearer"}

    


