from urllib.parse import urlparse

from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from app.auth import auth_bp
from app.auth.forms import LoginForm, RegistrationForm
from app.extensions import db
from app.models.user import User


def _is_safe_redirect(target: str) -> bool:
    """Reject open-redirect URLs — only allow same-host relative paths."""
    if not target:
        return False
    parsed = urlparse(target)
    return parsed.scheme == "" and parsed.netloc == ""


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Kullanıcı giriş sayfası."""
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()

        if user is None or not user.check_password(form.password.data):
            flash("Geçersiz kullanıcı adı veya şifre.", "danger")
            return redirect(url_for("auth.login"))

        if not user.is_active:
            flash("Hesabınız devre dışı bırakılmış. Yöneticinize başvurun.", "warning")
            return redirect(url_for("auth.login"))

        login_user(user, remember=form.remember.data)

        next_page = request.args.get("next")
        if not _is_safe_redirect(next_page):
            next_page = None

        flash("Giriş başarılı.", "success")
        return redirect(next_page or url_for("main.index"))

    return render_template("auth/login.html", form=form)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Yeni kullanıcı kayıt sayfası."""
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            department_id=form.department.data,
        )
        user.set_password(form.password.data)  # werkzeug hash
        db.session.add(user)
        db.session.commit()

        flash("Hesabınız oluşturuldu. Giriş yapabilirsiniz.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    """Oturumu kapat."""
    logout_user()
    flash("Oturumunuz kapatıldı.", "info")
    return redirect(url_for("main.index"))
