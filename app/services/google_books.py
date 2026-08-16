import requests
from flask import current_app

GOOGLE_BOOKS_API_URL = "https://www.googleapis.com/books/v1/volumes"
REQUEST_TIMEOUT = 5


class GoogleBooksError(Exception):
    pass


def get_book(volume_id):
    url = f"{GOOGLE_BOOKS_API_URL}/{volume_id}"
    params = {}
    api_key = current_app.config.get("GOOGLE_BOOKS_API_KEY")
    if api_key:
        params["key"] = api_key

    try:
        response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
    except requests.RequestException as exc:
        raise GoogleBooksError from exc

    if response.status_code != 200:
        raise GoogleBooksError(
            f"Google Books API returned status {response.status_code}"
        )

    try:
        data = response.json()
    except ValueError as exc:
        raise GoogleBooksError from exc

    return _normalize(data)


def search_books(query, max_results=20):
    params = {"q": query, "maxResults": max_results}
    api_key = current_app.config.get("GOOGLE_BOOKS_API_KEY")
    if api_key:
        params["key"] = api_key

    try:
        response = requests.get(
            GOOGLE_BOOKS_API_URL, params=params, timeout=REQUEST_TIMEOUT
        )
    except requests.RequestException as exc:
        raise GoogleBooksError from exc

    if response.status_code != 200:
        raise GoogleBooksError(
            f"Google Books API returned status {response.status_code}"
        )

    try:
        data = response.json()
    except ValueError as exc:
        raise GoogleBooksError from exc

    items = data.get("items", [])
    return [_normalize(item) for item in items]


def _normalize(item):
    volume_info = item.get("volumeInfo", {})
    images = volume_info.get("imageLinks", {})

    thumbnail = images.get("thumbnail") or images.get("smallThumbnail") or ""
    if thumbnail.startswith("http://"):
        thumbnail = "https://" + thumbnail[len("http://") :]

    return {
        "volume_id": item.get("id", ""),
        "title": volume_info.get("title", ""),
        "authors": volume_info.get("authors", []),
        "description": volume_info.get("description", ""),
        "thumbnail_url": thumbnail,
        "published_date": volume_info.get("publishedDate", ""),
    }
