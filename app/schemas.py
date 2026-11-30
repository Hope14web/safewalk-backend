from pydantic import BaseModel, EmailStr
import uuid
from datetime import datetime
from typing import List, Optional

class UserBase(BaseModel):
  email: EmailStr

class UserCreate(UserBase):
  password: str

class UserResponse(UserBase):
  id: uuid.UUID
  created_at: datetime
 
  class Config:
    from_attributes = True

class TrustedContactBase(BaseModel):
  name: str
  phone_number: str
  email: Optional[EmailStr] = None

class TrustedContactcreate(TrustedContactBase):
  pass

class UserLogin(BaseModel):
   email: EmailStr
   password: str

class TrustedContactResponse(TrustedContactBase):
  id: uuid.UUID
  user_id: uuid.UUID

  class Config:
    from_attributes = True
