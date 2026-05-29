import re
from typing import Dict

class ValidationError(ValueError):
    pass


_DEVICE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{3,64}$")
_EMAIL_RE = re.compile(r"^[^@]+@[^@]+\.[^@]+$")


def validate_device_payload(payload: Dict) -> Dict:
    if not isinstance(payload, dict):
        raise ValidationError("payload must be a JSON object")

    required = ("device_id", "model", "owner_email")
    for f in required:
        if f not in payload:
            raise ValidationError(f"missing required field: {f}")

    device_id = str(payload["device_id"]).strip()
    model = str(payload["model"]).strip()
    owner_email = str(payload["owner_email"]).strip()

    if not _DEVICE_ID_RE.match(device_id):
        raise ValidationError("device_id must be 3-64 chars, alphanumeric, underscore or hyphen")

    if not model or len(model) > 128:
        raise ValidationError("model must be a non-empty string up to 128 chars")

    if not _EMAIL_RE.match(owner_email):
        raise ValidationError("owner_email is not a valid email address")

    return {"device_id": device_id, "model": model, "owner_email": owner_email}
