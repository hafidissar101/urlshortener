import os
import secrets
from urllib.parse import urlparse

from flask import Flask, abort, redirect, render_template, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from prometheus_flask_exporter import PrometheusMetrics
from sqlalchemy import (Column, Integer, MetaData, String, Table, Text,
                        create_engine, insert, select, text, update)

engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///links.db"), pool_pre_ping=True)
meta = MetaData()
links = Table("links", meta,
              Column("code", String(16), primary_key=True),
              Column("url", Text, nullable=False),
              Column("clicks", Integer, nullable=False, default=0))


def create_app():
    app = Flask(__name__)
    limiter = Limiter(get_remote_address, app=app, storage_uri="memory://")
    meta.create_all(engine)
    PrometheusMetrics(app, group_by="url_rule", excluded_paths=["/health", "/metrics"])  # serves /metrics

    def page(status=200, **ctx):
        with engine.connect() as db:
            top = db.execute(select(links).order_by(links.c.clicks.desc()).limit(10)).all()
        return render_template("index.html", top=top,
                               version=os.getenv("APP_VERSION", "dev"), **ctx), status

    @app.get("/")
    def home():
        return page()

    @app.post("/shorten")
    @limiter.limit("10 per minute")
    def shorten():
        url = request.form.get("url", "").strip()
        parsed = urlparse(url)
        if len(url) > 2048:
            return page(400, error="That link is too long (maximum 2048 characters).")
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            return page(400, error="Enter a full link that starts with http:// or https://")
        code = secrets.token_urlsafe(5)
        with engine.begin() as db:
            db.execute(insert(links).values(code=code, url=url, clicks=0))
        return page(short=request.host_url + code)

    @app.errorhandler(429)
    def too_many(_):
        return page(429, error="Too many links created. Please wait a minute and try again.")

    @app.get("/health")
    def health():
        with engine.connect() as db:
            db.execute(text("SELECT 1"))
        return {"status": "ok"}

    @app.get("/<code>")
    def follow(code):
        with engine.begin() as db:
            url = db.execute(select(links.c.url).where(links.c.code == code)).scalar()
            if url is None:
                abort(404)
            db.execute(update(links).where(links.c.code == code)
                       .values(clicks=links.c.clicks + 1))
        return redirect(url)

    return app


if __name__ == "__main__":
    create_app().run(port=5000)
