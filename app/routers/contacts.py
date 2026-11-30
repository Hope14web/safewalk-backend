import uuid

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.routers.auth import get_current_user

router = APIRouter(prefix="/api/contacts", tags=["Trusted contacts"])


def _get_owned_contact(
    db: Session,
    user_id: uuid.UUID,
    contact_id: uuid.UUID,
) -> models.TrustedContact:
    contact = db.scalar(
        select(models.TrustedContact).where(
            models.TrustedContact.id == contact_id,
            models.TrustedContact.user_id == user_id,
        )
    )
    if contact is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trusted contact not found",
        )
    return contact


@router.post(
    "",
    response_model=schemas.TrustedContactResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_contact(
    contact: schemas.TrustedContactCreate,
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> models.TrustedContact:
    new_contact = models.TrustedContact(
        **contact.model_dump(),
        user_id=user.id,
    )
    db.add(new_contact)
    db.commit()
    db.refresh(new_contact)
    return new_contact


@router.get("", response_model=list[schemas.TrustedContactResponse])
def list_contacts(
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[models.TrustedContact]:
    return list(
        db.scalars(
            select(models.TrustedContact)
            .where(models.TrustedContact.user_id == user.id)
            .order_by(models.TrustedContact.name)
        )
    )


@router.get("/{contact_id}", response_model=schemas.TrustedContactResponse)
def read_contact(
    contact_id: uuid.UUID,
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> models.TrustedContact:
    return _get_owned_contact(db, user.id, contact_id)


@router.put("/{contact_id}", response_model=schemas.TrustedContactResponse)
def update_contact(
    contact_id: uuid.UUID,
    updates: schemas.TrustedContactUpdate,
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> models.TrustedContact:
    contact = _get_owned_contact(db, user.id, contact_id)
    for field, value in updates.model_dump().items():
        setattr(contact, field, value)
    db.commit()
    db.refresh(contact)
    return contact


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(
    contact_id: uuid.UUID,
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    contact = _get_owned_contact(db, user.id, contact_id)
    db.delete(contact)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
