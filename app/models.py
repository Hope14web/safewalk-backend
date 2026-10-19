import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class User(Base):
  __tablename__ = "users"

  id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
  email = Column(String, unique=True, index=True, nullable=False)
  password_hash = Column(String, nullable=False)
  created_at = Column(DateTime, default=datetime.utcnow)

  trusted_contacts = relationship("TrustedContact", back_populates="owner")

class TrustedContact(Base):
  __tablename__ = "trusted_contacts"

  id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
  user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
  name = Column(String, nullable=False)
  phone_number = Column(String, nullable=False)
  email = Column(String, nullable=True)

  owner = relationship("User", back_populates="trusted_contacts")
