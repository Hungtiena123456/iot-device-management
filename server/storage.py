from threading import Lock
from typing import Dict


class DuplicateDeviceError(RuntimeError):
    pass


class DeviceStorage:
    def __init__(self):
        self._devices: Dict[str, Dict] = {}
        self._lock = Lock()

    def add_device(self, device: Dict) -> Dict:
        device_id = device["device_id"]
        with self._lock:
            if device_id in self._devices:
                raise DuplicateDeviceError(f"device '{device_id}' already registered")
            # store a shallow copy to avoid external mutation
            record = dict(device)
            self._devices[device_id] = record
            return record

    def get_device(self, device_id: str):
        return self._devices.get(device_id)

    def clear(self):
        with self._lock:
            self._devices.clear()
