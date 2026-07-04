import functools

from langgraph.errors import GraphInterrupt

from app.graph.utils import serialize_state
from app.streaming import get_bus


def with_progress(node_name: str):
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(state):
            run_id = state.get("run_id")
            bus = get_bus()
            if run_id:
                bus.publish(run_id, {"type": "node_started", "node": node_name})
            try:
                result = fn(state)
            except GraphInterrupt:
                raise
            except Exception as exc:
                if run_id:
                    bus.publish(run_id, {"type": "node_error", "node": node_name, "error": str(exc)})
                raise
            if run_id:
                bus.publish(
                    run_id,
                    {"type": "node_completed", "node": node_name, "data": serialize_state(result or {})},
                )
            return result

        return wrapper

    return decorator
