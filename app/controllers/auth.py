import re

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user

from ..extensions import db
from ..models import User

bp = Blueprint("auth", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        errors = []

        if not name:
            errors.append("Nome é obrigatório.")
        if not email:
            errors.append("Email é obrigatório.")
        elif not EMAIL_RE.match(email):
            errors.append("Email inválido.")
        elif User.query.filter_by(email=email).first():
            errors.append("Já existe uma conta com este email.")
        if not password:
            errors.append("Senha é obrigatória.")
        elif len(password) < 8:
            errors.append("A senha deve ter pelo menos 8 caracteres.")

        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("auth/register.html"), 400

        user = User(name=name, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash("Cadastro realizado com sucesso.", "success")
        return redirect(url_for("index"))

    return render_template("auth/register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()
        if user is None or not user.check_password(password):
            flash("Email ou senha inválidos.", "error")
            return render_template("auth/login.html"), 401

        login_user(user)
        flash(f"Bem-vindo, {user.name}!", "success")
        return redirect(url_for("index"))

    return render_template("auth/login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    logout_user()
    flash("Você saiu da sua conta.", "success")
    return redirect(url_for("index"))
