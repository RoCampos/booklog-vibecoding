from datetime import datetime

import pytest
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Reading, User


def _create_user(name="Bruno", email="bruno@example.com"):
    user = User(name=name, email=email)
    user.set_password("secret123")
    db.session.add(user)
    db.session.commit()
    return user


def _create_reading(
    user_id,
    volume_id="vol_1",
    title="Livro",
    authors="Autor A, Autor B",
    thumbnail_url="https://example.com/capa.jpg",
    comment=None,
):
    reading = Reading(
        user_id=user_id,
        google_volume_id=volume_id,
        title=title,
        authors=authors,
        thumbnail_url=thumbnail_url,
        comment=comment,
    )
    db.session.add(reading)
    db.session.commit()
    return reading


def test_create_reading_persists_all_fields(app, user):
    with app.app_context():
        reading = _create_reading(
            user.id, authors=None, thumbnail_url=None, comment="Muito bom"
        )
        db.session.refresh(reading)

        assert reading.id is not None
        assert reading.user_id == user.id
        assert reading.google_volume_id == "vol_1"
        assert reading.title == "Livro"
        assert reading.authors is None
        assert reading.thumbnail_url is None
        assert reading.comment == "Muito bom"
        assert isinstance(reading.read_at, datetime)


def test_duplicate_volume_for_same_user_rejected(app, user):
    with app.app_context():
        _create_reading(user.id)

        with pytest.raises(IntegrityError):
            _create_reading(user.id)
        db.session.rollback()


def test_same_volume_allowed_for_different_users(app, user):
    with app.app_context():
        _create_reading(user.id)
        other = _create_user()
        reading = _create_reading(other.id)

        assert reading.user_id == other.id
        readings = db.session.execute(
            db.select(Reading).filter_by(google_volume_id="vol_1")
        ).scalars()
        assert len(list(readings)) == 2


def test_reading_relationship_user_round_trip(app, user):
    with app.app_context():
        reading = _create_reading(user.id)
        reloaded_user = db.session.get(User, user.id)

        assert reading.user.id == user.id
        assert reloaded_user.readings[0].id == reading.id
