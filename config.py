import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------
# Database: MySQL is the intended/production target (per the project
# brief). Set these via environment variables (or a .env file loaded by
# python-dotenv) to point at your MySQL server:
#
#   DB_USER=root
#   DB_PASSWORD=yourpassword
#   DB_HOST=localhost
#   DB_PORT=3306
#   DB_NAME=attendx
#
# If no DB_HOST is set, we fall back to a local SQLite file so the app
# runs out of the box with zero setup while you're still getting MySQL
# installed — same models, same code, just point DB_HOST at MySQL when
# you're ready and nothing else changes.
# ---------------------------------------------------------------------

DB_HOST = os.environ.get("DB_HOST")

if DB_HOST:
    DB_USER = os.environ.get("DB_USER", "root")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
    DB_PORT = os.environ.get("DB_PORT", "3306")
    DB_NAME = os.environ.get("DB_NAME", "attendx")
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )
else:
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "instance", "attendx.db")
SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "dev-secret-key-change-me"
)
SQLALCHEMY_DATABASE_URI = (
    f"mysql+pymysql://"
    f"{os.environ.get('DB_USER', 'root')}:"
    f"{os.environ.get('DB_PASSWORD', '')}@"
    f"{os.environ.get('DB_HOST', 'localhost')}:"
    f"{os.environ.get('DB_PORT', '3306')}/"
    f"{os.environ.get('DB_NAME', 'attendx')}"
)

SQLALCHEMY_TRACK_MODIFICATIONS = False
FACES_DIR = os.path.join(BASE_DIR, "instance", "faces")
MODEL_DIR = os.path.join(BASE_DIR, "instance", "model")
