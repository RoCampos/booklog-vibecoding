import os

import pytest

from app.services.google_books import search_books

pytestmark = pytest.mark.integration

REQUIRED_KEYS = {
    "volume_id",
    "title",
    "authors",
    "description",
    "thumbnail_url",
    "published_date",
}


@pytest.mark.skipif(
    os.environ.get("RUN_INTEGRATION_TESTS") != "1",
    reason="Chamadas reais à Google Books API desabilitadas",
)
def test_search_returns_real_normalized_books(app):
    with app.app_context():
        books = search_books("python", max_results=5)

    assert books
    for book in books:
        assert REQUIRED_KEYS <= set(book)
        assert book["title"]
