"""Flask application."""
from __future__ import annotations

from pathlib import Path

from flask import Flask, send_from_directory

from database import connect, init_schema, seed_data


def create_app() -> Flask:
    app = Flask(__name__, static_folder="frontend")
    BASE = Path(__file__).resolve().parent

    def conn_factory():
        return connect()

    conn = connect()
    init_schema(conn)
    seed_data(conn)
    conn.close()

    app.config["CONN"] = conn_factory

    from routes.dashboard import bp as dash_bp
    from routes.performance import bp as perf_bp
    from routes.recommendations import bp as rec_bp
    from routes.students import bp as stu_bp

    app.register_blueprint(stu_bp)
    app.register_blueprint(perf_bp)
    app.register_blueprint(rec_bp)
    app.register_blueprint(dash_bp)

    @app.get("/")
    def ui():
        return send_from_directory(BASE / "frontend", "index.html")

    @app.get("/dashboard.js")
    def js():
        return send_from_directory(BASE / "frontend", "dashboard.js")

    @app.get("/style.css")
    def css():
        return send_from_directory(BASE / "frontend", "style.css")

    return app


app = create_app()


if __name__ == "__main__":
    app.run(port=5050, debug=False)
