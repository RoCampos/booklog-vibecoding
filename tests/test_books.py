import pytest

from app.controllers import books as books_controller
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
