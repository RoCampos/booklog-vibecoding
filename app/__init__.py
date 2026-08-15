import os

from dotenv import load_dotenv
from flask import Flask, render_template

from .extensions import db, login_manager


def create_app(test_config=None):
    load_dotenv()

    app = Flask(__name__, instance_relative_config=True)

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev"),
        SQLALCHEMY_DATABASE_URI=os.environ.get(
            "DATABASE_URL", "sqlite:///booklog.db"
        ),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        GOOGLE_BOOKS_API_KEY=os.environ.get("GOOGLE_BOOKS_API_KEY"),
    )

    if test_config is not None:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Faça login para acessar esta página."
    login_manager.login_message_category = "error"

    from .controllers import auth_bp, books_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(books_bp)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.errorhandler(404)
    def not_found(error):
        return render_template("index.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template("index.html"), 500

    with app.app_context():
        db.create_all()

    return app
