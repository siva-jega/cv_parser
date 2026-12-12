"""Flask REST API: JWT auth with hashed passwords, single and bulk resume parsing."""

from __future__ import annotations

import os
import secrets
from datetime import timedelta

from flask import Flask, jsonify, request
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    create_refresh_token,
    get_jwt_identity,
    jwt_required,
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from cv_parser import __version__
from cv_parser.bulk import BulkLimitError, parse_many
from cv_parser.extract import UnsupportedFormatError
from cv_parser.parser import parse_bytes
from cv_parser.taxonomy import load_taxonomy

db = SQLAlchemy()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.update(
        SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "sqlite:///cv_parser.db"),
        # Without JWT_SECRET_KEY a random key is used, so tokens stop working after a restart.
        JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY") or secrets.token_urlsafe(32),
        JWT_ACCESS_TOKEN_EXPIRES=timedelta(minutes=int(os.getenv("JWT_ACCESS_MINUTES", "30"))),
        MAX_CONTENT_LENGTH=int(os.getenv("MAX_UPLOAD_MB", "25")) * 1024 * 1024,
        BULK_WORKERS=int(os.getenv("BULK_WORKERS", "4")),
    )
    app.config.update(config or {})
    db.init_app(app)
    JWTManager(app)
    with app.app_context():
        db.create_all()

    def _credentials():
        data = request.get_json(silent=True) or request.form
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""
        return email, password

    @app.get("/health")
    def health():
        return {"status": "ok", "version": __version__, "skills_loaded": len(load_taxonomy())}

    @app.post("/auth/register")
    def register():
        email, password = _credentials()
        if "@" not in email or len(password) < 8:
            return jsonify(error="A valid email and a password of at least 8 characters are required"), 400
        if db.session.execute(db.select(User).filter_by(email=email)).scalar_one_or_none():
            return jsonify(error="User already exists"), 409
        db.session.add(User(email=email, password_hash=generate_password_hash(password)))
        db.session.commit()
        return jsonify(message="User created"), 201

    @app.post("/auth/login")
    def login():
        email, password = _credentials()
        user = db.session.execute(db.select(User).filter_by(email=email)).scalar_one_or_none()
        if not user or not check_password_hash(user.password_hash, password):
            return jsonify(error="Invalid email or password"), 401
        return jsonify(
            access_token=create_access_token(identity=email),
            refresh_token=create_refresh_token(identity=email),
        )

    @app.post("/auth/refresh")
    @jwt_required(refresh=True)
    def refresh():
        return jsonify(access_token=create_access_token(identity=get_jwt_identity()))

    @app.post("/parse")
    @jwt_required()
    def parse_one():
        upload = request.files.get("file")
        if upload is None or not upload.filename:
            return jsonify(error="Send the resume as multipart field 'file'"), 400
        try:
            result = parse_bytes(upload.read(), secure_filename(upload.filename))
        except UnsupportedFormatError as exc:
            return jsonify(error=str(exc)), 415
        except Exception:
            app.logger.exception("parse failed")
            return jsonify(error="Could not read this file"), 422
        return jsonify(result.to_dict())

    @app.post("/parse/bulk")
    @jwt_required()
    def parse_bulk():
        uploads = request.files.getlist("files")
        if not uploads:
            return jsonify(error="Send resumes (or .zip archives) as multipart field 'files'"), 400
        files = [(secure_filename(u.filename or "upload"), u.read()) for u in uploads]
        try:
            results = parse_many(files, workers=app.config["BULK_WORKERS"])
        except BulkLimitError as exc:
            return jsonify(error=str(exc)), 413
        return jsonify(count=len(results), results=results)

    @app.errorhandler(413)
    def too_large(_error):
        return jsonify(error="Upload is too large"), 413

    return app


def main() -> None:  # pragma: no cover - thin wrapper
    create_app().run(host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "5000")))
