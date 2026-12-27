"""In-memory registry for the local POC, not production persistence."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Vehicle:
    vehicle_id: str
    make: str
    model: str
    year: int


class Registry:
    def __init__(self) -> None:
        self._vehicles: dict[str, Vehicle] = {}
        self._bindings: dict[str, str] = {}

    def register(self, vehicle: Vehicle) -> None:
        if vehicle.vehicle_id in self._vehicles:
            raise ValueError("Vehicle already registered")
        self._vehicles[vehicle.vehicle_id] = vehicle

    def bind(self, device_id: str, vehicle_id: str) -> None:
        if vehicle_id not in self._vehicles:
            raise ValueError("Unknown vehicle")
        if device_id in self._bindings:
            raise ValueError("Device already bound")
        self._bindings[device_id] = vehicle_id

    def resolve(self, device_id: str) -> Vehicle | None:
        vehicle_id = self._bindings.get(device_id)
        return self._vehicles[vehicle_id] if vehicle_id is not None else None
