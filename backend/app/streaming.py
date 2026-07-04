import queue
import threading


class EventBus:
    def __init__(self):
        self._lock = threading.Lock()
        self._subscribers: dict[str, list[queue.Queue]] = {}
        self._history: dict[str, list[dict]] = {}

    def subscribe(self, run_id: str) -> queue.Queue:
        q: queue.Queue = queue.Queue()
        with self._lock:
            for event in self._history.get(run_id, []):
                q.put({**event, "_replay": True})
            self._subscribers.setdefault(run_id, []).append(q)
        return q

    def unsubscribe(self, run_id: str, q: queue.Queue):
        with self._lock:
            subs = self._subscribers.get(run_id, [])
            if q in subs:
                subs.remove(q)

    def publish(self, run_id: str, event: dict):
        with self._lock:
            self._history.setdefault(run_id, []).append(event)
            subs = list(self._subscribers.get(run_id, []))
        for q in subs:
            q.put(event)


_bus = EventBus()


def get_bus() -> EventBus:
    return _bus
