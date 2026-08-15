from werkzeug.security import check_password_hash

from app.extensions import db
from app.models import User

VALID_DATA = {"name": "Ana", "email": "ana@example.com", "password": "secret123"}


def _count_users():
    return len(db.session.execute(db.select(User)).scalars().all())


def test_register_page_returns_200(client):
    response = client.get("/register")
    assert response.status_code == 200


def test_register_valid_user_redirects_and_hashes_password(app, client):
    response = client.post("/register", data=VALID_DATA)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")

    with app.app_context():
        user = db.session.execute(
            db.select(User).filter_by(email="ana@example.com")
        ).scalar_one()
        assert user.name == "Ana"
        assert user.password_hash != "secret123"
        assert check_password_hash(user.password_hash, "secret123")


def test_register_duplicate_email_rejected(app, client):
    client.post("/register", data=VALID_DATA)

    response = client.post(
        "/register",
        data={"name": "Bruno", "email": "ana@example.com", "password": "another1"},
    )
    assert response.status_code == 400

    with app.app_context():
        assert _count_users() == 1


def test_register_missing_fields_rejected(app, client):
    response = client.post("/register", data={"name": "", "email": "", "password": ""})
    assert response.status_code == 400

    with app.app_context():
        assert _count_users() == 0


def test_register_short_password_rejected(app, client):
    response = client.post(
        "/register",
        data={"name": "Ana", "email": "ana@example.com", "password": "short"},
    )
    assert response.status_code == 400

    with app.app_context():
        assert _count_users() == 0


def test_register_invalid_email_rejected(app, client):
    response = client.post(
        "/register",
        data={"name": "Ana", "email": "nao-e-email", "password": "secret123"},
    )
    assert response.status_code == 400

    with app.app_context():
        assert _count_users() == 0


def test_login_page_returns_200(client):
    response = client.get("/login")
    assert response.status_code == 200


def test_login_valid_credentials_authenticates(client, user):
    response = client.post(
        "/login", data={"email": "ana@example.com", "password": "secret123"}
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")

    with client.session_transaction() as session:
        assert session["_user_id"] == str(user.id)


def test_login_wrong_password_rejected(client, user):
    response = client.post(
        "/login", data={"email": "ana@example.com", "password": "wrongpass1"}
    )
    assert response.status_code == 401

    with client.session_transaction() as session:
        assert "_user_id" not in session


def test_login_unknown_email_rejected(client):
    response = client.post(
        "/login", data={"email": "naoexiste@example.com", "password": "secret123"}
    )
    assert response.status_code == 401

    with client.session_transaction() as session:
        assert "_user_id" not in session


def test_logout_clears_session(client, user):
    client.post("/login", data={"email": "ana@example.com", "password": "secret123"})

    response = client.post("/logout")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")

    with client.session_transaction() as session:
        assert "_user_id" not in session
