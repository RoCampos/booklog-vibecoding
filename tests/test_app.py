import pytest

from app import create_app


@pytest.fixture()
def app():
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
        }
    )
    yield app


@pytest.fixture()
def client(app):
    return app.test_client()


def test_index_returns_200(client):
    response = client.get("/")
    assert response.status_code == 200


def test_unknown_route_returns_404(client):
    response = client.get("/pagina-inexistente")
    assert response.status_code == 404
