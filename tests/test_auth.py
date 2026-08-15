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
