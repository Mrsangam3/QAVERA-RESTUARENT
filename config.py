import os
import tempfile
from urllib.parse import parse_qs, quote_plus, urlencode, urlparse, urlunparse
from dotenv import load_dotenv

load_dotenv()


def _normalize_database_url(raw_url: str) -> tuple[str, dict]:
    """Normalize PostgreSQL and MySQL URLs for SQLAlchemy 2.x + cloud SSL."""
    url = raw_url.strip()

    # PostgreSQL (Aiven, Neon, Supabase, Render, Railway)
    if url.startswith("postgres://"):
        return "postgresql+psycopg2://" + url[len("postgres://"):], {}
    if url.startswith("postgresql://"):
        return "postgresql+psycopg2://" + url[len("postgresql://"):], {}
    if url.startswith("postgresql+"):
        return url, {}

    # MySQL (Aiven, TiDB Cloud, Railway, local)
    if url.startswith("mysql://"):
        url = "mysql+pymysql://" + url[len("mysql://"):]

    if url.startswith("mysql+"):
        parsed = urlparse(url)
        query = parse_qs(parsed.query, keep_blank_values=True)
        connect_args: dict = {}

        # Providers like Aiven append ?ssl-mode=REQUIRED which PyMySQL rejects as a kwarg
        ssl_mode_vals = query.pop("ssl-mode", None) or query.pop("ssl_mode", None)
        ssl_vals = query.pop("ssl", None)
        if ssl_mode_vals or ssl_vals or os.getenv("MYSQL_SSL", "").lower() in ("1", "true", "required"):
            connect_args["ssl"] = {}

        if "charset" not in query:
            query["charset"] = ["utf8mb4"]

        clean_query = urlencode(query, doseq=True)
        clean_url = urlunparse(parsed._replace(query=clean_query))
        return clean_url, connect_args

    return url, {}


def build_database_config() -> tuple[str, dict]:
    """Build SQLAlchemy database URI and engine options from environment variables."""
    engine_options: dict = {
        "pool_pre_ping": True,
        "pool_recycle": 280,
    }

    direct_url = os.getenv("DATABASE_URL")
    if direct_url:
        uri, connect_args = _normalize_database_url(direct_url)
        if connect_args:
            engine_options["connect_args"] = connect_args
        return uri, engine_options

    mysql_host = os.getenv("MYSQL_HOST")
    # On Vercel without DATABASE_URL or MYSQL_HOST configured yet, fall back to ephemeral /tmp SQLite
    # so the site boots for preview; set DATABASE_URL in Vercel for persistent production storage.
    if os.getenv("VERCEL") and not mysql_host:
        tmp_db = os.path.join(tempfile.gettempdir(), "qavera_preview.db").replace("\\", "/")
        return f"sqlite:///{tmp_db}", {"pool_pre_ping": True}

    host = mysql_host or "127.0.0.1"
    port = os.getenv("MYSQL_PORT", "3306")
    user = quote_plus(os.getenv("MYSQL_USER", "root"))
    password = quote_plus(os.getenv("MYSQL_PASSWORD", ""))
    database = os.getenv("MYSQL_DB", "qavera_db")
    auth = f"{user}:{password}" if password else user

    if os.getenv("MYSQL_SSL", "").lower() in ("1", "true", "required"):
        engine_options["connect_args"] = {"ssl": {}}

    return f"mysql+pymysql://{auth}@{host}:{port}/{database}?charset=utf8mb4", engine_options


_DB_URI, _ENGINE_OPTIONS = build_database_config()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "qavera-dev-secret-key-change-in-production")
    SQLALCHEMY_DATABASE_URI = _DB_URI
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = _ENGINE_OPTIONS
    FLASK_ADMIN_SWATCH = "sandstone"
