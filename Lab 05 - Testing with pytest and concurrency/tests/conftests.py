"""
Shared global fixtures for the pytest suite. 
"""

from datetime import datetime
import pytest
from log_pipeline_revamp.models import LogEntry

@pytest.fixture
def sample_log_entries() -> list[LogEntry]:
    """Standarized LogEntry set for filtering tests"""
    return [
        LogEntry(
            timestamp=datetime(2026, 10, 20, 10, 0, 0),
            level="INFO",
            service="auth_service",
            message="User login successful",
        ),
        LogEntry(
            timestamp=datetime(2026, 10, 20, 10, 2, 45),
            level="ERROR",
            service="payment_getaway",
            message="Card processor declined transaction",
        ),
        LogEntry(
            timestamp=datetime(2026, 10, 20, 10, 0, 0),
            level="ERROR",
            service="db_service",
            message="Connection timeout to postgres",
        ),
        LogEntry(
            timestamp=datetime(2026, 10, 20, 10, 0, 0),
            level="WARNING",
            service="db_service",
            message="Slow query detected (>500ms)",
        ),
    ]

@pytest.fixture
def raw_log_lines() -> list[str]:
    """docstring.lol"""
    return [
        "2026-10-20 10:00:00 [INFO] auth_service: User login successful", 
        "2026-10-20 10:01:15 [ERROR] db_service: Connection timeout to postgres", 
        "2026-10-20 10:02:45 [ERROR] payment_gateway: Card processor declined transaction", 
        ]

