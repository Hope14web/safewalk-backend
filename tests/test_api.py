from datetime import datetime, timedelta, timezone
import os
import uuid

from jose import jwt
from sqlalchemy.exc import OperationalError

from app import database
from app.auth_utils import ALGORITHM
from app.database import get_db


def register(client, email="walk@example.com", password="safe-password-123"):
    return client.post(
        "/api/auth/register",
        json={"email": email, "password": password},
    )


def login(client, email="walk@example.com", password="safe-password-123"):
    return client.post(
        "/api/auth/login",
        json={"email": email, "password": password},
    )


def test_all_successful_endpoints(client):
    assert client.get("/").status_code == 200

    created_user = register(client)
    assert created_user.status_code == 201
    assert "password_hash" not in created_user.json()

    token_response = login(client)
    assert token_response.status_code == 200
    token = token_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    current_user = client.get("/api/auth/me", headers=headers)
    assert current_user.status_code == 200
    assert current_user.json()["email"] == "walk@example.com"

    contact_response = client.post(
        "/api/contacts",
        headers=headers,
        json={
            "name": "Alex",
            "phone_number": "+1-555-0100",
            "email": "alex@example.com",
        },
    )
    assert contact_response.status_code == 201
    contact_id = contact_response.json()["id"]

    listed_contacts = client.get("/api/contacts", headers=headers)
    assert listed_contacts.status_code == 200
    assert len(listed_contacts.json()) == 1

    read_contact = client.get(f"/api/contacts/{contact_id}", headers=headers)
    assert read_contact.status_code == 200

    updated_contact = client.put(
        f"/api/contacts/{contact_id}",
        headers=headers,
        json={"name": "Alex Updated", "phone_number": "+1-555-0101"},
    )
    assert updated_contact.status_code == 200
    assert updated_contact.json()["name"] == "Alex Updated"

    deleted_contact = client.delete(
        f"/api/contacts/{contact_id}",
        headers=headers,
    )
    assert deleted_contact.status_code == 204
    assert client.get(f"/api/contacts/{contact_id}", headers=headers).status_code == 404


def test_registration_login_and_validation_errors(client):
    assert register(client, password="short").status_code == 422
    assert register(client).status_code == 201
    assert register(client, email="WALK@example.com").status_code == 409
    assert login(client, password="incorrect-password").status_code == 401
    assert login(client, email="missing@example.com").status_code == 401


def test_tokens_are_required_and_invalid_or_expired_tokens_are_rejected(client):
    assert client.get("/api/auth/me").status_code == 401
    assert client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer not-a-token"},
    ).status_code == 401

    expired_token = jwt.encode(
        {
            "sub": str(uuid.uuid4()),
            "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
        },
        os.environ["SECRET_KEY"],
        algorithm=ALGORITHM,
    )
    assert client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {expired_token}"},
    ).status_code == 401


def test_contact_records_are_private_to_their_owner(client):
    assert register(client).status_code == 201
    owner_token = login(client).json()["access_token"]
    contact = client.post(
        "/api/contacts",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={"name": "Alex", "phone_number": "+1-555-0100"},
    )
    assert contact.status_code == 201

    assert register(
        client,
        email="other@example.com",
        password="another-safe-password",
    ).status_code == 201
    other_token = login(
        client,
        email="other@example.com",
        password="another-safe-password",
    ).json()["access_token"]
    response = client.get(
        f"/api/contacts/{contact.json()['id']}",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert response.status_code == 404


def test_database_errors_return_service_unavailable(client, monkeypatch):
    class OfflineSession:
        def scalar(self, _statement):
            raise OperationalError("SELECT", {}, OSError("database unavailable"))

        def rollback(self):
            pass

        def close(self):
            pass

    monkeypatch.setattr(database, "SessionLocal", lambda: OfflineSession())
    client.app.dependency_overrides[get_db] = database.get_db

    response = login(client)
    assert response.status_code == 503
    assert response.json()["detail"] == "Database temporarily unavailable"
