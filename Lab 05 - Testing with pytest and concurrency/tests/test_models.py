"""test_models.py - Unit test for LogEntry factory."""

from _pytest.raises import raises
import pytest
from log_pipeline_revamp.models import LogEntry
from log_pipeline_revamp.errors import LogParseError

def test_log_entry_from_raw_line_success() -> None:
    """Validates correct LogEntry instance from a text"""

    line = "2026-10-20 10:00:00 [INFO] auth_service: Login OK"
    entry = LogEntry.from_raw_line(line)

    assert entry.level == "INFO"
    assert entry.service == "auth_service"
    assert entry.message == "Login OK"
    assert entry.timestamp.year == 2026

@pytest.mark.parametrize(
    "invalid_line, expected_reason",
    [
        ("", "Línea vacía no procesable"),
        ("2026-10-20 10:00:00 [INFO]", "Número insuficiente de campos"),
        ("INVALID_DATE 10:00:00 [INFO] srv: msg", "Formato de fecha u hora inválido"),
        ("2026-10-20 10:00:00 [INFO] srv_no_colon", "Falta el delimitador 'service: message'"),
    ],
)

def test_log_entry_from_raw_line_raises_parse_error(
    invalid_line: str,
    expected_reason: str,
) -> None:
    """Verifies that LogParseError throws when the is a malformed line"""
    with pytest.raises(LogParseError) as exc_info:
        LogEntry.from_raw_line(invalid_line)

    assert expected_reason in str(exc_info.value)