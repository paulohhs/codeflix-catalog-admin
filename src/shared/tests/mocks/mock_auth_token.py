import os
from datetime import datetime, timedelta, timezone

import dotenv
import jwt
import pytest
from rest_framework.test import APIClient

dotenv.load_dotenv()

ADMIN_ROLES = [
    "offline_access",
    "admin",
    "uma_authorization",
    "default-roles-codeflix",
]
USER_ROLES = [
    "offline_access",
    "uma_authorization",
    "default-roles-codeflix",
]


def _test_private_key() -> str:
    raw = os.getenv("TEST_AUTH_PRIVATE_KEY")
    if not raw:
        raise RuntimeError("TEST_AUTH_PRIVATE_KEY não definida (veja .env.example)")
    return f"-----BEGIN PRIVATE KEY-----\n{raw}\n-----END PRIVATE KEY-----\n"


def make_token(
    roles: list[str], expires_in: int = 300, private_key: str | None = None
) -> str:
    payload = {
        "aud": "account",
        "exp": datetime.now(timezone.utc) + timedelta(seconds=expires_in),
        "realm_access": {"roles": roles},
    }
    return jwt.encode(payload, private_key or _test_private_key(), algorithm="RS256")


@pytest.fixture(autouse=True)  # Garante a execução a cada teste
def use_test_auth_public_key(monkeypatch) -> None:
    public_key = os.getenv("TEST_AUTH_PUBLIC_KEY")
    if not public_key:
        raise RuntimeError("TEST_AUTH_PUBLIC_KEY não definida (veja .env.example)")
    monkeypatch.setenv("AUTH_PUBLIC_KEY", public_key)


@pytest.fixture
def mock_token_admin() -> str:
    return make_token(ADMIN_ROLES)


@pytest.fixture
def mock_token_user() -> str:
    return make_token(USER_ROLES)


@pytest.fixture(scope="function")
def authenticated_api_client(mock_token_admin: str) -> APIClient:
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {mock_token_admin}")
    return client
