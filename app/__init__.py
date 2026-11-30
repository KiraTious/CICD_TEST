import os

from flask import Flask

from . import db
from .routes import bp


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config["DB_PATH"] = os.environ.get("DB_PATH", "data/taskboard.db")
    # APP_VERSION подставляется при сборке образа (git sha), см. Dockerfile
    app.config["APP_VERSION"] = os.environ.get("APP_VERSION", "dev")
    if config:
        app.config.update(config)

    db.init_db(app.config["DB_PATH"])
    app.register_blueprint(bp)
    return app
