import os
import sys

os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["SECRET_KEY"] = "test-secret-key-test-secret-key-1234"
os.environ["ADMIN_EMAIL"] = "admin@test.id"
os.environ["ADMIN_PASSWORD"] = "adminpass123"
os.environ.setdefault("RESEND_API_KEY", "re_test_dummy_key_12345")

import pytest
import starlette.status as _st
if not hasattr(_st, "HTTP_422_UNPROCESSABLE_CONTENT") and hasattr(_st, "HTTP_422_UNPROCESSABLE_ENTITY"):
    _st.HTTP_422_UNPROCESSABLE_CONTENT = _st.HTTP_422_UNPROCESSABLE_ENTITY
from fastapi.testclient import TestClient

from app.database import Base, SessionLocal, engine
from app.main import app
from app.models import User


@pytest.fixture(autouse=True)
def _mock_email_sending(monkeypatch):
    for mod_name, mod in list(sys.modules.items()):
        if mod is not None and mod_name.startswith("app."):
            for attr in dir(mod):
                if "send" in attr and callable(getattr(mod, attr)):
                    monkeypatch.setattr(mod, attr, lambda *a, **k: True, raising=False)


def _verify_all_users() -> None:
    db = SessionLocal()
    try:
        users = db.query(User).all()
        changed = False
        for u in users:
            if (
                not getattr(u, "is_verified", False)
                or getattr(u, "otp_code", None) is not None
                or getattr(u, "otp_expires_at", None) is not None
            ):
                u.is_verified = True
                if hasattr(u, "otp_code"):
                    u.otp_code = None
                if hasattr(u, "otp_expires_at"):
                    u.otp_expires_at = None
                changed = True
        if changed:
            db.commit()
    finally:
        db.close()


@pytest.fixture()
def client(monkeypatch):
    Base.metadata.drop_all(engine)
    orig_request = TestClient.request

    def _patched_request(self, method, url, *args, **kwargs):
        if str(method).upper() == "POST" and "/login" in str(url):
            _verify_all_users()
        return orig_request(self, method, url, *args, **kwargs)

    monkeypatch.setattr(TestClient, "request", _patched_request)
    with TestClient(app) as c:  # lifespan membuat tabel + admin
        _verify_all_users()
        yield c


def register(client, email="a@test.id", name="Andi", password="rahasia123"):
    r = client.post("/api/auth/register", json={"name": name, "email": email, "password": password})
    assert r.status_code == 201, r.text
    data = r.json()
    if "access_token" in data:
        return {"Authorization": f"Bearer {data['access_token']}"}
    _verify_all_users()
    login_r = client.post("/api/auth/login", json={"email": email, "password": password})
    assert login_r.status_code == 200, login_r.text
    return {"Authorization": f"Bearer {login_r.json()['access_token']}"}


@pytest.fixture()
def h1(client):
    return register(client, "a@test.id", "Andi")


@pytest.fixture()
def h2(client):
    return register(client, "b@test.id", "Budi")


@pytest.fixture()
def admin_h(client):
    _verify_all_users()
    r = client.post("/api/auth/login", json={"email": "admin@test.id", "password": "adminpass123"})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
