import os
import pytest
from server.app import app, storage, API_KEY
from server.validators import validate_device_payload, ValidationError

@pytest.fixture(autouse=True)
def clear_storage():
    storage.clear()
    yield
    storage.clear()

@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()

def headers_with_key(key=None):
    if key is None:
        key = os.environ.get("DEVICE_REG_API_KEY", "dev-key")
    return {"X-API-Key": key, "Content-Type": "application/json"}

def test_successful_registration(client):
    payload = {"device_id": "dev-123", "model": "sensor-v1", "owner_email": "owner@example.com"}
    rv = client.post("/devices/register", json=payload, headers=headers_with_key())
    assert rv.status_code == 201
    data = rv.get_json()
    assert data["device_id"] == payload["device_id"]
    assert storage.get_device(payload["device_id"]) is not None

def test_duplicate_registration(client):
    payload = {"device_id": "dup-1", "model": "m", "owner_email": "a@b.com"}
    rv1 = client.post("/devices/register", json=payload, headers=headers_with_key())
    assert rv1.status_code == 201
    rv2 = client.post("/devices/register", json=payload, headers=headers_with_key())
    assert rv2.status_code == 409
    assert "already registered" in rv2.get_json().get("error", "")

def test_missing_api_key(client):
    payload = {"device_id": "no-key", "model": "m", "owner_email": "a@b.com"}
    rv = client.post("/devices/register", json=payload)  # no header
    assert rv.status_code == 401

def test_invalid_payload_missing_field(client):
    payload = {"device_id": "x", "model": "m"}  # missing owner_email
    rv = client.post("/devices/register", json=payload, headers=headers_with_key())
    assert rv.status_code == 400

def test_invalid_payload_bad_email(client):
    payload = {"device_id": "goodid", "model": "m", "owner_email": "not-an-email"}
    rv = client.post("/devices/register", json=payload, headers=headers_with_key())
    assert rv.status_code == 400

def test_validator_unit_good():
    payload = {"device_id": "abc_123", "model": "mod", "owner_email": "x@y.z"}
    out = validate_device_payload(payload)
    assert out["device_id"] == "abc_123"

def test_validator_unit_bad():
    with pytest.raises(ValidationError):
        validate_device_payload({"device_id": "!!", "model": "m", "owner_email": "a@b.com"})
