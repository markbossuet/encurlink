"""Encurlink: encurtador de links feito com Flask e SQLite."""
import os
import secrets
import sqlite3
import string
import re
from contextlib import closing
from urllib.parse import urlsplit

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for
from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)
# No GitHub Codespaces o app fica atrás de um proxy: usa o endereço público nos links.
if os.environ.get("CODESPACES") == "true":
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
app.config["DATABASE"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "encurlink.db")

ALPHABET = string.ascii_letters + string.digits
ALIAS_RE = re.compile(r"[A-Za-z0-9_-]{3,30}")
RESERVED = {"api", "static"}
MAX_URL = 2048


def connect():
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    conn.execute(
        """CREATE TABLE IF NOT EXISTS links (
               code TEXT PRIMARY KEY,
               url TEXT NOT NULL,
               clicks INTEGER NOT NULL DEFAULT 0,
               created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
           )"""
    )
    return conn


def normalize_url(raw):
    """Devolve a URL pronta para salvar, ou None se for inválida."""
    url = raw.strip()
    if not url or len(url) > MAX_URL or any(c.isspace() or not c.isprintable() for c in url):
        return None
    if "://" not in url:
        url = "https://" + url
    try:
        parts = urlsplit(url)
        host = parts.hostname
    except ValueError:
        return None
    if parts.scheme not in ("http", "https") or not host or "." not in host:
        return None
    return url


def to_dict(row):
    return {
        "code": row["code"],
        "url": row["url"],
        "clicks": row["clicks"],
        "short_url": url_for("follow", code=row["code"], _external=True),
    }


def error(message, status=400):
    return jsonify(error=message), status


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/links")
def list_links():
    with closing(connect()) as db:
        rows = db.execute("SELECT * FROM links ORDER BY created_at DESC, rowid DESC LIMIT 20").fetchall()
    return jsonify([to_dict(r) for r in rows])


@app.post("/api/links")
def create_link():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error("Envie os dados em JSON.")

    url = normalize_url(str(data.get("url") or ""))
    if not url:
        return error("Digite um link válido, como https://exemplo.com")

    alias = str(data.get("alias") or "").strip()
    if alias and (not ALIAS_RE.fullmatch(alias) or alias.lower() in RESERVED):
        return error("Apelido inválido: use de 3 a 30 letras, números, - ou _")

    with closing(connect()) as db:
        for _ in range(5):
            code = alias or "".join(secrets.choice(ALPHABET) for _ in range(6))
            try:
                with db:
                    db.execute("INSERT INTO links (code, url) VALUES (?, ?)", (code, url))
            except sqlite3.IntegrityError:
                if alias:
                    return error("Esse apelido já está em uso.", 409)
                continue
            row = db.execute("SELECT * FROM links WHERE code = ?", (code,)).fetchone()
            return jsonify(to_dict(row)), 201
    return error("Não foi possível gerar o link. Tente novamente.", 500)


@app.get("/<code>")
def follow(code):
    with closing(connect()) as db:
        row = db.execute("SELECT url FROM links WHERE code = ?", (code,)).fetchone()
        if not row:
            abort(404)
        with db:
            db.execute("UPDATE links SET clicks = clicks + 1 WHERE code = ?", (code,))
    return redirect(row["url"], code=302)


@app.errorhandler(404)
def not_found(_):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
