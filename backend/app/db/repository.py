import json
import os
import sqlite3
import threading
from datetime import datetime, timezone


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    run_id TEXT PRIMARY KEY,
    idea TEXT NOT NULL,
    status TEXT NOT NULL,
    error_detail TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    node_name TEXT NOT NULL,
    state_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS approvals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


class SqliteRepository:
    def __init__(self, path: str):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        self._path = path
        self._lock = threading.Lock()
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    def _connect(self):
        return sqlite3.connect(self._path, check_same_thread=False)

    def create_run(self, run_id: str, idea: str):
        with self._lock, self._connect() as conn:
            conn.execute(
                "INSERT INTO runs (run_id, idea, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (run_id, idea, "running", _now(), _now()),
            )

    def update_run_status(self, run_id: str, status: str, error_detail: str = None):
        with self._lock, self._connect() as conn:
            conn.execute(
                "UPDATE runs SET status = ?, error_detail = ?, updated_at = ? WHERE run_id = ?",
                (status, error_detail, _now(), run_id),
            )

    def add_snapshot(self, run_id: str, node_name: str, state: dict):
        with self._lock, self._connect() as conn:
            conn.execute(
                "INSERT INTO snapshots (run_id, node_name, state_json, created_at) VALUES (?, ?, ?, ?)",
                (run_id, node_name, json.dumps(state), _now()),
            )

    def add_approval(self, run_id: str, payload: dict):
        with self._lock, self._connect() as conn:
            conn.execute(
                "INSERT INTO approvals (run_id, payload_json, created_at) VALUES (?, ?, ?)",
                (run_id, json.dumps(payload), _now()),
            )

    def get_approvals(self, run_id: str):
        with self._connect() as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM approvals WHERE run_id = ? ORDER BY id ASC", (run_id,)
            ).fetchall()
            return [{**dict(r), "payload_json": json.loads(r["payload_json"])} for r in rows]

    def get_run(self, run_id: str):
        with self._connect() as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT * FROM runs WHERE run_id = ?", (run_id,)).fetchone()
            return dict(row) if row else None

    def list_runs(self):
        with self._connect() as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("SELECT * FROM runs ORDER BY created_at DESC").fetchall()
            return [dict(r) for r in rows]

    def get_snapshots(self, run_id: str):
        with self._connect() as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM snapshots WHERE run_id = ? ORDER BY id ASC", (run_id,)
            ).fetchall()
            return [{**dict(r), "state_json": json.loads(r["state_json"])} for r in rows]

    def get_latest_snapshot(self, run_id: str):
        with self._connect() as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                "SELECT * FROM snapshots WHERE run_id = ? ORDER BY id DESC LIMIT 1", (run_id,)
            ).fetchone()
            if not row:
                return None
            return {**dict(row), "state_json": json.loads(row["state_json"])}


class InMemoryRepository:
    def __init__(self):
        self._lock = threading.Lock()
        self._runs = {}
        self._snapshots = {}
        self._approvals = {}

    def create_run(self, run_id: str, idea: str):
        with self._lock:
            self._runs[run_id] = {
                "run_id": run_id,
                "idea": idea,
                "status": "running",
                "error_detail": None,
                "created_at": _now(),
                "updated_at": _now(),
            }
            self._snapshots[run_id] = []
            self._approvals[run_id] = []

    def update_run_status(self, run_id: str, status: str, error_detail: str = None):
        with self._lock:
            if run_id in self._runs:
                self._runs[run_id]["status"] = status
                self._runs[run_id]["error_detail"] = error_detail
                self._runs[run_id]["updated_at"] = _now()

    def add_snapshot(self, run_id: str, node_name: str, state: dict):
        with self._lock:
            self._snapshots.setdefault(run_id, []).append(
                {"run_id": run_id, "node_name": node_name, "state_json": state, "created_at": _now()}
            )

    def add_approval(self, run_id: str, payload: dict):
        with self._lock:
            self._approvals.setdefault(run_id, []).append(
                {"run_id": run_id, "payload_json": payload, "created_at": _now()}
            )

    def get_approvals(self, run_id: str):
        return self._approvals.get(run_id, [])

    def get_run(self, run_id: str):
        return self._runs.get(run_id)

    def list_runs(self):
        return sorted(self._runs.values(), key=lambda r: r["created_at"], reverse=True)

    def get_snapshots(self, run_id: str):
        return self._snapshots.get(run_id, [])

    def get_latest_snapshot(self, run_id: str):
        snaps = self._snapshots.get(run_id, [])
        return snaps[-1] if snaps else None


_repository = None


def init_repository(no_db: bool, sqlite_path: str):
    global _repository
    _repository = InMemoryRepository() if no_db else SqliteRepository(sqlite_path)
    return _repository


def get_repository():
    if _repository is None:
        raise RuntimeError("Repository not initialized -- call init_repository() at app startup")
    return _repository
