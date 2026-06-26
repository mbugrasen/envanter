from flask import Flask, render_template, request, session
from config import config_by_name
from app.extensions import db, migrate, login_manager, csrf, babel

def get_locale():
    # Session'da dil varsa onu kullan, yoksa request'ten en uygununu bul (varsayılan 'tr')
    if request.args.get('lang'):
        session['lang'] = request.args.get('lang')
    return session.get('lang', request.accept_languages.best_match(['tr', 'en', 'ru'])) or 'tr'


def create_app(config_name="development"):
    """Application factory."""

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # ── Extensions ──────────────────────────────────────────
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    babel.init_app(app, locale_selector=get_locale)

    # ── Blueprints ──────────────────────────────────────────
    from app.auth import auth_bp
    from app.main import main_bp
    from app.inventory import inventory_bp
    from app.requests import requests_bp
    from app.admin import admin_bp
    from app.api import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(inventory_bp, url_prefix="/inventory")
    app.register_blueprint(requests_bp, url_prefix="/requests")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(api_bp, url_prefix="/api")

    # ── Shell Context ───────────────────────────────────────
    @app.shell_context_processor
    def make_shell_context():
        from app.models import (
            Category,
            Department,
            InventoryItem,
            InventoryRequest,
            RequestLog,
            User,
        )

        return {
            "db": db,
            "User": User,
            "Department": Department,
            "Category": Category,
            "InventoryItem": InventoryItem,
            "InventoryRequest": InventoryRequest,
            "RequestLog": RequestLog,
        }

    # ── Error Handlers ──────────────────────────────────────
    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template("errors/500.html"), 500

    return app
