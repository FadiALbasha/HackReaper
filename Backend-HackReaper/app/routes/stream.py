import queue

from flask import Response, stream_with_context

from app.services.realtime import sse_format, subscribe, unsubscribe
from . import api_bp


@api_bp.get("/events/stream")
def stream_events():
    """Server-Sent Events endpoint for the live dashboard feed."""

    def event_stream():
        q = subscribe()
        try:
            yield sse_format("ready", '{"message":"connected"}')
            while True:
                try:
                    payload = q.get(timeout=20)
                    yield sse_format("attack_event", payload)
                except queue.Empty:
                    yield ": heartbeat\n\n"
        finally:
            unsubscribe(q)

    return Response(stream_with_context(event_stream()), mimetype="text/event-stream")
