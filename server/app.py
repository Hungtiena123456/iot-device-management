from flask import Flask, request, jsonify
import os

from server.validators import validate_device_payload, ValidationError
from server.storage import DeviceStorage, DuplicateDeviceError

API_KEY = os.environ.get("DEVICE_REG_API_KEY", "dev-key")

app = Flask(__name__)
storage = DeviceStorage()


@app.route("/devices/register", methods=["POST"])
def register_device():
    key = request.headers.get("X-API-Key")
    if key != API_KEY:
        return jsonify({"error": "invalid or missing API key"}), 401

    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"error": "invalid JSON payload"}), 400

    try:
        device = validate_device_payload(payload)
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400

    try:
        stored = storage.add_device(device)
    except DuplicateDeviceError as e:
        return jsonify({"error": str(e)}), 409

    return jsonify(stored), 201

# expose for tests
__all__ = ["app", "storage", "API_KEY"]
