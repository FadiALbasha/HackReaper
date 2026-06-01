import json
import queue
import threading
from typing import Iterable

_subscribers: set[queue.Queue] = set()
_lock = threading.Lock()


def subscribe() -> queue.Queue:
    q: queue.Queue = queue.Queue(maxsize=100)
    with _lock:
        _subscribers.add(q)
    return q


def unsubscribe(q: queue.Queue) -> None:
    with _lock:
        _subscribers.discard(q)


def publish_event(event: dict) -> None:
    payload = json.dumps(event, default=str)
    with _lock:
        subscribers = list(_subscribers)
    for q in subscribers:
        try:
            q.put_nowait(payload)
        except queue.Full:
            # Drop stale clients instead of blocking ingestion.
            unsubscribe(q)


def sse_format(event_name: str, data: str) -> str:
    return f"event: {event_name}\ndata: {data}\n\n"
