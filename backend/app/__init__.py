from flask import Flask
from flask_cors import CORS

from app.config import Config
from app.db.repository import init_repository
from app.graph.builder import build_graph
from app.graph.checkpointer import build_checkpointer
from app.graph.runner import set_graph
from app.routes.runs import bp as runs_bp


def create_app():
    app = Flask(__name__)
    CORS(app)

    init_repository(Config.NO_DB, Config.SQLITE_PATH)
    checkpointer = build_checkpointer()
    graph = build_graph(checkpointer=checkpointer)
    set_graph(graph)

    app.register_blueprint(runs_bp)

    @app.get("/api/health")
    def health():
        return {"status": "ok", "no_db": Config.NO_DB}

    return app
