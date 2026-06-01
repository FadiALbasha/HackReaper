from flask import Blueprint, jsonify

api_bp = Blueprint("api", __name__)


@api_bp.get("/health")
def health():
    return jsonify({"status": "ok", "service": "hack-reaper-backend"}), 200


# Import route modules after creating the blueprint.
from . import events, stats, stream, alerts  # noqa: E402,F401
