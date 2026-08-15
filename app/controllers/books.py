from flask import Blueprint, flash, render_template, request

from ..services.google_books import GoogleBooksError, search_books

bp = Blueprint("books", __name__)


@bp.route("/books/search")
def search():
    query = request.args.get("q", "").strip()
    results = None

    if query:
        try:
            results = search_books(query)
        except GoogleBooksError:
            flash(
                "Não foi possível consultar a Google Books. Tente novamente.",
                "error",
            )

    return render_template("books/search.html", query=query, results=results)
