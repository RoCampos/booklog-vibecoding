import requests
import pytest

from app.services import google_books
from app.services.google_books import GoogleBooksError, get_book, search_books


class FakeResponse:
    def __init__(self, status_code=200, payload=None):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload


def _make_item(**overrides):
    item = {
        "id": "vol_1",
        "volumeInfo": {
            "title": "Livro Teste",
            "authors": ["Autor A", "Autor B"],
            "description": "Descrição do livro.",
            "publishedDate": "2020",
            "imageLinks": {"thumbnail": "http://ex.com/capa.jpg"},
        },
    }
    item["volumeInfo"].update(overrides.get("volumeInfo", {}))
    return item


def _patch_get(monkeypatch, response):
    monkeypatch.setattr(
        google_books.requests, "get", lambda *args, **kwargs: response
    )


def test_search_returns_normalized_books(app, monkeypatch):
    _patch_get(
        monkeypatch,
        FakeResponse(200, {"items": [_make_item()]}),
    )

    with app.app_context():
        books = search_books("teste")

    assert books[0] == {
        "volume_id": "vol_1",
        "title": "Livro Teste",
        "authors": ["Autor A", "Autor B"],
        "description": "Descrição do livro.",
        "thumbnail_url": "https://ex.com/capa.jpg",
        "published_date": "2020",
    }


def test_search_normalizes_missing_fields(app, monkeypatch):
    _patch_get(
        monkeypatch,
        FakeResponse(200, {"items": [{"id": "vol_2", "volumeInfo": {"title": "Só"}}]}),
    )

    with app.app_context():
        books = search_books("teste")

    assert books[0] == {
        "volume_id": "vol_2",
        "title": "Só",
        "authors": [],
        "description": "",
        "thumbnail_url": "",
        "published_date": "",
    }


def test_search_without_items_returns_empty_list(app, monkeypatch):
    _patch_get(monkeypatch, FakeResponse(200, {"totalItems": 0}))

    with app.app_context():
        assert search_books("teste") == []


def test_search_http_error_raises(app, monkeypatch):
    _patch_get(monkeypatch, FakeResponse(500, {}))

    with app.app_context():
        with pytest.raises(GoogleBooksError):
            search_books("teste")


def test_search_connection_error_raises(app, monkeypatch):
    def raise_error(*args, **kwargs):
        raise requests.ConnectionError("sem conexão")

    monkeypatch.setattr(google_books.requests, "get", raise_error)

    with app.app_context():
        with pytest.raises(GoogleBooksError):
            search_books("teste")


def test_search_invalid_json_raises(app, monkeypatch):
    _patch_get(monkeypatch, FakeResponse(200, payload=ValueError("invalido")))

    with app.app_context():
        with pytest.raises(GoogleBooksError):
            search_books("teste")


def test_get_book_returns_normalized_volume(app, monkeypatch):
    _patch_get(monkeypatch, FakeResponse(200, _make_item()))

    with app.app_context():
        book = get_book("vol_1")

    assert book == {
        "volume_id": "vol_1",
        "title": "Livro Teste",
        "authors": ["Autor A", "Autor B"],
        "description": "Descrição do livro.",
        "thumbnail_url": "https://ex.com/capa.jpg",
        "published_date": "2020",
    }


def test_get_book_http_error_raises(app, monkeypatch):
    _patch_get(monkeypatch, FakeResponse(404, {}))

    with app.app_context():
        with pytest.raises(GoogleBooksError):
            get_book("inexistente")


def test_get_book_connection_error_raises(app, monkeypatch):
    def raise_error(*args, **kwargs):
        raise requests.ConnectionError("sem conexão")

    monkeypatch.setattr(google_books.requests, "get", raise_error)

    with app.app_context():
        with pytest.raises(GoogleBooksError):
            get_book("vol_1")
