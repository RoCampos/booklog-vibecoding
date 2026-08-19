import pytest

from app.controllers import books as books_controller
from app.extensions import db
from app.models import Reading, User
from app.services.google_books import GoogleBooksError

SAMPLE_BOOKS = [
    {
        "volume_id": "vol_1",
        "title": "Livro Um",
        "authors": ["Autor A"],
        "description": "Descrição um.",
        "thumbnail_url": "https://ex.com/um.jpg",
        "published_date": "2020",
    },
    {
        "volume_id": "vol_2",
        "title": "Livro Dois",
        "authors": [],
        "description": "",
        "thumbnail_url": "",
        "published_date": "",
    },
]


def test_search_page_returns_200(client):
    response = client.get("/books/search")
    assert response.status_code == 200


def test_search_empty_query_does_not_call_service(client, monkeypatch):
    def fail(*args, **kwargs):
        raise AssertionError("search_books não deveria ser chamado")

    monkeypatch.setattr(books_controller, "search_books", fail)

    response = client.get("/books/search", query_string={"q": ""})
    assert response.status_code == 200
    assert "Buscar livros" in response.get_data(as_text=True)


def test_search_renders_results(client, monkeypatch):
    monkeypatch.setattr(books_controller, "search_books", lambda q: SAMPLE_BOOKS)

    response = client.get("/books/search", query_string={"q": "flask"})
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Livro Um" in body
    assert "Autor A" in body
    assert "Livro Dois" in body


def test_search_shows_lido_badge_for_read_books(client, user, monkeypatch):
    client.post("/login", data={"email": "ana@example.com", "password": "secret123"})

    client.post(
        "/books/vol_1/read",
        data={"title": "Livro Um", "authors": "", "thumbnail_url": "", "comment": ""},
    )

    monkeypatch.setattr(books_controller, "search_books", lambda q: SAMPLE_BOOKS)
    response = client.get("/books/search", query_string={"q": "livro"})
    body = response.get_data(as_text=True)

    assert "Lido \u2713" in body
    assert "Livro Um" in body
    assert "Livro Dois" in body


def test_search_no_results_message(client, monkeypatch):
    monkeypatch.setattr(books_controller, "search_books", lambda q: [])

    response = client.get("/books/search", query_string={"q": "zzz"})
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Nenhum livro encontrado" in body


def test_search_api_error_flashes(client, monkeypatch):
    def raise_error(q):
        raise GoogleBooksError("falhou")

    monkeypatch.setattr(books_controller, "search_books", raise_error)

    response = client.get("/books/search", query_string={"q": "flask"})
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Não foi possível consultar a Google Books" in body


REGISTER_DATA = {
    "title": "Livro Teste",
    "authors": "Autor A",
    "thumbnail_url": "https://ex.com/capa.jpg",
    "comment": "Muito bom",
}


def test_register_read_success(client, user):
    client.post("/login", data={"email": "ana@example.com", "password": "secret123"})

    response = client.post(
        "/books/vol_1/read",
        data=REGISTER_DATA,
    )
    assert response.status_code == 302

    with client.application.app_context():
        reading = Reading.query.filter_by(google_volume_id="vol_1").first()
        assert reading is not None
        assert reading.title == "Livro Teste"
        assert reading.user_id == user.id
        assert reading.comment == "Muito bom"


def test_register_read_duplicate(client, user):
    client.post("/login", data={"email": "ana@example.com", "password": "secret123"})

    client.post("/books/vol_1/read", data=REGISTER_DATA)
    response = client.post("/books/vol_1/read", data=REGISTER_DATA)
    assert response.status_code == 302

    with client.application.app_context():
        assert Reading.query.filter_by(google_volume_id="vol_1").count() == 1


def test_register_read_unauthenticated(client):
    response = client.post("/books/vol_1/read", data=REGISTER_DATA)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_register_read_missing_title(client, user):
    client.post("/login", data={"email": "ana@example.com", "password": "secret123"})

    response = client.post(
        "/books/vol_1/read",
        data={"title": "", "authors": "", "thumbnail_url": "", "comment": ""},
    )
    assert response.status_code == 302

    with client.application.app_context():
        assert Reading.query.filter_by(google_volume_id="vol_1").first() is None


def test_library_unauthenticated(client):
    response = client.get("/library")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_library_empty(client, user):
    client.post("/login", data={"email": "ana@example.com", "password": "secret123"})

    response = client.get("/library")
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Nenhum livro registrado" in body


def test_library_shows_readings(client, user):
    client.post("/login", data={"email": "ana@example.com", "password": "secret123"})

    client.post(
        "/books/vol_1/read",
        data={"title": "Livro Um", "authors": "Autor A", "thumbnail_url": "", "comment": "Bom"},
    )

    response = client.get("/library")
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Livro Um" in body
    assert "Autor A" in body
    assert "Bom" in body


def test_library_isolation(app, client, user):
    with app.app_context():
        other = User(name="Bruno", email="bruno@example.com")
        other.set_password("secret123")
        db.session.add(other)
        db.session.commit()

        reading = Reading(
            user_id=other.id,
            google_volume_id="vol_99",
            title="Livro Outro",
            authors=None,
            thumbnail_url=None,
            comment=None,
        )
        db.session.add(reading)
        db.session.commit()

    client.post("/login", data={"email": "ana@example.com", "password": "secret123"})

    response = client.get("/library")
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Livro Outro" not in body
