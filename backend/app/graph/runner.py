import threading

from langgraph.types import Command

from app.db.repository import get_repository
from app.graph.utils import serialize_state
from app.streaming import get_bus

_graph = None


def set_graph(graph):
    global _graph
    _graph = graph


def get_graph():
    if _graph is None:
        raise RuntimeError("Graph not initialized -- call set_graph() at app startup")
    return _graph


def _drive(run_id: str, invoke_arg, config: dict):
    graph = get_graph()
    repo = get_repository()
    bus = get_bus()
    try:
        result = graph.invoke(invoke_arg, config=config)
    except Exception as exc:
        repo.update_run_status(run_id, "error", error_detail=str(exc))
        bus.publish(run_id, {"type": "run_error", "error": str(exc)})
        return

    full_state = graph.get_state(config).values
    repo.add_snapshot(run_id, "run_snapshot", serialize_state(full_state))

    if isinstance(result, dict) and "__interrupt__" in result:
        interrupt_obj = result["__interrupt__"][0]
        repo.update_run_status(run_id, "waiting_for_approval")
        bus.publish(run_id, {"type": "interrupt", "payload": interrupt_obj.value})
    else:
        repo.update_run_status(run_id, "completed")
        bus.publish(run_id, {"type": "done", "state": serialize_state(full_state)})


def start_run(run_id: str, idea: str):
    repo = get_repository()
    repo.create_run(run_id, idea)
    config = {"configurable": {"thread_id": run_id}}
    thread = threading.Thread(
        target=_drive, args=(run_id, {"run_id": run_id, "idea": idea}, config), daemon=True
    )
    thread.start()


def resume_run(run_id: str, resume_payload: dict):
    repo = get_repository()
    repo.add_approval(run_id, resume_payload)
    repo.update_run_status(run_id, "running")
    config = {"configurable": {"thread_id": run_id}}
    thread = threading.Thread(
        target=_drive, args=(run_id, Command(resume=resume_payload), config), daemon=True
    )
    thread.start()
