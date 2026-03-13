import os
from pathlib import Path
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
import mysql.connector

# ── Server ────────────────────────────────────────────────────────────────────
HOST = "0.0.0.0"
PORT = 5000

# ── MySQL connection settings — update these to match your MySQL server ───────
MYSQL_USER     = os.environ.get("MYSQL_USER", "root")
MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "password")
MYSQL_HOST     = os.environ.get("MYSQL_HOST", "localhost")
MYSQL_PORT     = int(os.environ.get("MYSQL_PORT", 3306))
MYSQL_DB       = os.environ.get("MYSQL_DB", "skills")

# ── Upload folder ─────────────────────────────────────────────────────────────
UPLOAD_FOLDER = Path(__file__).parent.parent / "resumes"
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

# ── Flask app ─────────────────────────────────────────────────────────────────
app = Flask(__name__, template_folder="templates")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB

# ── JWT ───────────────────────────────────────────────────────────────────────
app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY", "change-me-in-production")
jwt = JWTManager(app)

# ── SQLAlchemy ────────────────────────────────────────────────────────────────
app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+mysqlconnector://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# ── MySQL connector pool (used by resumeparser/skills.py) ─────────────────────
try:
    connection = mysql.connector.connect(
        pool_name="mypool",
        pool_size=5,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        database=MYSQL_DB,
        use_unicode=True,
        charset="utf8",
    )
    connection.close()
except Exception as e:
    print(f"[config] Warning: could not connect to MySQL — {e}")
    connection = None
