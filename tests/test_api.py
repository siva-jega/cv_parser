import io

import pytest

from cv_parser.api import User, create_app, db


@pytest.fixture
def client(tmp_path):
    app = create_app({"SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'test.db'}", "TESTING": True})
    with app.test_client() as c:
        c.application = app
        yield c


def _token(client, email="dev@example.com", password="s3cure-pass"):
    client.post("/auth/register", json={"email": email, "password": password})
    return client.post("/auth/login", json={"email": email, "password": password}).get_json()["access_token"]


def test_health(client):
    body = client.get("/health").get_json()
    assert body["status"] == "ok" and body["skills_loaded"] > 18_000


def test_register_validates_and_rejects_duplicates(client):
    assert client.post("/auth/register", json={"email": "x@example.com", "password": "short"}).status_code == 400
    assert client.post("/auth/register", json={"email": "x@example.com", "password": "long-enough"}).status_code == 201
    assert client.post("/auth/register", json={"email": "X@example.com", "password": "long-enough"}).status_code == 409


def test_passwords_are_stored_hashed(client):
    client.post("/auth/register", json={"email": "h@example.com", "password": "plain-text-pw"})
    with client.application.app_context():
        user = db.session.execute(db.select(User).filter_by(email="h@example.com")).scalar_one()
    assert user.password_hash != "plain-text-pw" and user.password_hash.startswith(("scrypt:", "pbkdf2:"))


def test_login_rejects_wrong_password(client):
    client.post("/auth/register", json={"email": "w@example.com", "password": "right-password"})
    assert client.post("/auth/login", json={"email": "w@example.com", "password": "wrong-password"}).status_code == 401


def test_parse_requires_a_token(client):
    assert client.post("/parse").status_code == 401


def test_parse_single_resume(client, resume_text):
    token = _token(client)
    response = client.post(
        "/parse",
        headers={"Authorization": f"Bearer {token}"},
        data={"file": (io.BytesIO(resume_text.encode()), "priya.txt")},
        content_type="multipart/form-data",
    )
    body = response.get_json()

    assert response.status_code == 200
    assert body["emails"] == ["priya.natarajan@example.com"]
    assert "Kubernetes" in {s["name"] for s in body["skills"]}


def test_parse_rejects_unsupported_type(client):
    token = _token(client)
    response = client.post(
        "/parse",
        headers={"Authorization": f"Bearer {token}"},
        data={"file": (io.BytesIO(b"x"), "resume.exe")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 415


def test_bulk_parse(client, resume_text, docx_bytes):
    token = _token(client)
    response = client.post(
        "/parse/bulk",
        headers={"Authorization": f"Bearer {token}"},
        data={"files": [(io.BytesIO(resume_text.encode()), "a.txt"), (io.BytesIO(docx_bytes), "b.docx")]},
        content_type="multipart/form-data",
    )
    body = response.get_json()

    assert response.status_code == 200 and body["count"] == 2
    assert all(r["ok"] for r in body["results"])
