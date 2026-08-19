from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..models import Reading
from ..services.google_books import GoogleBooksError, get_book, search_books

bp = Blueprint("books", __name__)


@bp.route("/library")
@login_required
def library():
    readings = (
        Reading.query.filter_by(user_id=current_user.id)
        .order_by(Reading.read_at.desc())
        .all()
    )
    return render_template("books/library.html", readings=readings)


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

    read_ids = set()
    if current_user.is_authenticated:
        read_ids = {
            r.google_volume_id
            for r in Reading.query.filter_by(user_id=current_user.id).all()
        }

    return render_template(
        "books/search.html", query=query, results=results, read_ids=read_ids
    )


@bp.route("/books/<volume_id>/read", methods=["POST"])
@login_required
def register_read(volume_id):
    title = request.form.get("title", "").strip()
    authors = request.form.get("authors", "")
    thumbnail_url = request.form.get("thumbnail_url", "")
    comment = request.form.get("comment", "").strip()

    if not title:
        flash("Dados do livro incompletos.", "error")
        return redirect(url_for("books.search"))

    reading = Reading(
        user_id=current_user.id,
        google_volume_id=volume_id,
        title=title,
        authors=authors or None,
        thumbnail_url=thumbnail_url or None,
        comment=comment or None,
    )

    try:
        db.session.add(reading)
        db.session.commit()
        flash("Livro registrado com sucesso.", "success")
    except Exception:
        db.session.rollback()
        flash("Você já registrou este livro.", "error")

    return redirect(url_for("books.search"))
