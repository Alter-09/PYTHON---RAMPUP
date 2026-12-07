"""Data models for log processing."""

from dataclasses import dataclass
from datetime import datetime

from log_pipeline_revamp.errors import LogParseError


@dataclass(frozen=True)
class LogEntry:
    """Immutable model representing an individual log event."""

    timestamp: datetime
    level: str
    service: str
    message: str

    @classmethod
    def from_raw_line(cls, line: str) -> "LogEntry":
        """Factory method that transforms a raw text line into a LogEntry instance."""
        clean = line.strip()
        if not clean:
            raise LogParseError(line, "Empty line cannot be processed")

        # Support dash-separated format: 'YYYY-MM-DD HH:MM:SS - LEVEL - MESSAGE'
        if " - " in clean:
            dash_parts = clean.split(" - ", 2)
            if len(dash_parts) == 3:
                try:
                    timestamp = datetime.strptime(
                        dash_parts[0].strip(), "%Y-%m-%d %H:%M:%S"
                    )
                except ValueError as e:
                    raise LogParseError(
                        line, f"Invalid date or time format: {e}"
                    ) from e

                level = dash_parts[1].strip().upper()
                rest = dash_parts[2].strip()
                if ":" in rest:
                    service, message = rest.split(":", 1)
                    return cls(
                        timestamp=timestamp,
                        level=level,
                        service=service.strip(),
                        message=message.strip(),
                    )
                return cls(
                    timestamp=timestamp,
                    level=level,
                    service="system",
                    message=rest,
                )

        parts = clean.split(" ", 3)
        if len(parts) < 4:
            raise LogParseError(
                line, "Insufficient number of fields (minimum 4 expected)"
            )

        raw_date, raw_time, raw_level, rest = parts
        try:
            timestamp = datetime.strptime(f"{raw_date} {raw_time}", "%Y-%m-%d %H:%M:%S")
        except ValueError as e:
            raise LogParseError(line, f"Invalid date or time format: {e}") from e

        level = raw_level.strip("[]").upper()
        if ":" not in rest:
            raise LogParseError(line, "Missing 'service: message' delimiter")

        service, message = rest.split(":", 1)
        return cls(
            timestamp=timestamp,
            level=level,
            service=service.strip(),
            message=message.strip(),
        )
