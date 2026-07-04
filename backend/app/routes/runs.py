import json
import uuid

from flask import Blueprint, Response, jsonify, request, stream_with_context

from app.db.repository import get_repository
from app.graph.runner import resume_run, start_run
from app.streaming import get_bus

bp = Blueprint("runs", __name__, url_prefix="/api/runs")


@bp.post("")
def create_run():
    body = request.get_json(force=True) or {}
    idea = (body.get("idea") or "").strip()
    if not idea:
        return jsonify({"error": "idea is required"}), 400
    run_id = str(uuid.uuid4())
    start_run(run_id, idea)
    return jsonify({"run_id": run_id}), 201


@bp.get("")
def list_runs():
    return jsonify(get_repository().list_runs())


@bp.get("/<run_id>")
def get_run(run_id):
    repo = get_repository()
    run = repo.get_run(run_id)
    if not run:
        return jsonify({"error": "not found"}), 404
    snapshot = repo.get_latest_snapshot(run_id)
    return jsonify({"run": run, "state": snapshot["state_json"] if snapshot else None})


@bp.get("/<run_id>/prd")
def get_prd(run_id):
    snapshot = get_repository().get_latest_snapshot(run_id)
    if not snapshot:
        return jsonify({"error": "not found"}), 404
    return jsonify({"prd_document": snapshot["state_json"].get("prd_document")})


@bp.post("/<run_id>/resume")
def resume(run_id):
    repo = get_repository()
    if not repo.get_run(run_id):
        return jsonify({"error": "not found"}), 404
    payload = request.get_json(force=True) or {}
    resume_run(run_id, payload)
    return jsonify({"status": "resumed"}), 202


@bp.get("/<run_id>/stream")
def stream(run_id):
    bus = get_bus()
    q = bus.subscribe(run_id)

    def gen():
        try:
            while True:
                event = q.get()
                is_replay = event.get("_replay", False)
                yield f"data: {json.dumps(event)}\n\n"
                if not is_replay and event.get("type") in ("interrupt", "done", "run_error"):
                    break
        finally:
            bus.unsubscribe(run_id, q)

    return Response(
        stream_with_context(gen()),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
