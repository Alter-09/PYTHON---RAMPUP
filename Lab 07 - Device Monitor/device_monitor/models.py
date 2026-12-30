""""""
from typing import Any, Dict, Optional
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum

class DeviceStatus(str, Enum):
    """"""
    
    ACTIVE = "active"
    ERROR = "error"
    OFFLINE = "offline"

@dataclass(frozen=True)
class Device:
    """"""

    device_id: str
    status: DeviceStatus
    cpu_usage: float
    ram_usage: float
    uptime_seconds: int
    firmware_version: str
    last_error: Optional[str] = None
    last_seen: str =  field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    # VALIDATORS FOR EACH FIELD
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Device":
        """"""
        required_fields = ["device_id", "status", "cpu_usage", "ram_usage", "uptime_seconds", "firmware_version"]
        for field_name in required_fields:
            if field_name not in data:
                raise ValueError(f"Missing required field '{field_name}' in device payload.")

        raw_status = str(data["status"]).lower()
        try:
            status_enum = DeviceStatus(raw_status)
        except ValueError:
            raise ValueError(f"Invalid device status '{data['status']}'. Must be active, error, or offline. ")

        #
        cpu = float(data["cpu_usage"])
        ram = float(data["ram_usage"])

        if not (0.0 <= cpu <= 100.0):
            raise ValueError(f"CPU Usage {cpu}% out of bounds")
        if not (0.0 <= ram <= 100.0):
            raise ValueError(f"RAM Usage {ram}% out of bounds [0.0, 100.0]")
        
        uptime = int(data["uptime_seconds"])
        if uptime < 0:
            raise ValueError(f"Uptime {uptime} cannot be negative")
        
        return cls (
            device_id=str(data["device_id"]),
            status=status_enum,
            cpu_usage=cpu,
            ram_usage=ram,
            uptime_seconds=uptime,
            firmware_version=str(data["firmware_version"]),
            last_error=data.get("last_error"),
            last_seen=str(data.get("last_seen", datetime.now(timezone.utc).isoformat())),
        )
            