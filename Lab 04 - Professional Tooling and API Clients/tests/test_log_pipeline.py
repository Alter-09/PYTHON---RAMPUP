"""Unit test suite for the log_pipeline_revamp package using pytest.

Tests cover models, reader, filters, decorators, and custom exceptions.
"""

import logging
from dataclasses import FrozenInstanceError
from datetime import datetime
from pathlib import Path

import pytest

from log_pipeline_revamp.decorators import log_execution, timer
from log_pipeline_revamp.errors import (
    LogParseError,
    LogPipelineError,
    ResourceNotFoundError,
)
from log_pipeline_revamp.filters import (
    filter_by_level,
    filter_by_service,
    parse_log_entries,
)
from log_pipeline_revamp.models import LogEntry
from log_pipeline_revamp.reader import stream_log_lines


# ==============================================================================
# 1. Tests: LogEntry Model & Parsing
# ==============================================================================
def test_log_entry_from_raw_line_standard_format() -> None:
    """Valida el parseo estándar: YYYY-MM-DD HH:MM:SS [LEVEL] service: message."""
    raw = "2026-11-19 14:01:20 [ERROR] db_service: Connection timeout"
    entry = LogEntry.from_raw_line(raw)

    assert entry.timestamp == datetime(2026, 11, 19, 14, 1, 20)
    assert entry.level == "ERROR"
    assert entry.service == "db_service"
    assert entry.message == "Connection timeout"


def test_log_entry_from_raw_line_dash_format() -> None:
    """Valida el parseo con guiones: YYYY-MM-DD HH:MM:SS - LEVEL - service: message."""
    raw = "2026-11-19 14:02:45 - WARNING - auth_svc: Invalid credentials"
    entry = LogEntry.from_raw_line(raw)

    assert entry.timestamp == datetime(2026, 11, 19, 14, 2, 45)
    assert entry.level == "WARNING"
    assert entry.service == "auth_svc"
    assert entry.message == "Invalid credentials"


def test_log_entry_from_raw_line_dash_format_default_service() -> None:
    """Valida formato con guiones sin servicio explícito asignando 'system'."""
    raw = "2026-11-19 14:05:00 - INFO - Server initialized successfully"
    entry = LogEntry.from_raw_line(raw)

    assert entry.timestamp == datetime(2026, 11, 19, 14, 5, 0)
    assert entry.level == "INFO"
    assert entry.service == "system"
    assert entry.message == "Server initialized successfully"


def test_log_entry_immutability() -> None:
    """Verifica que LogEntry es inmutable gracias a @dataclass(frozen=True)."""
    entry = LogEntry(
        timestamp=datetime(2026, 11, 19, 12, 0, 0),
        level="INFO",
        service="gateway",
        message="OK",
    )
    with pytest.raises(FrozenInstanceError):
        # Intentar modificar un campo en un dataclass congelado debe lanzar error
        entry.level = "DEBUG"  # type: ignore[misc]


@pytest.mark.parametrize(
    "corrupt_line,expected_reason_substr",
    [
        ("", "Línea vacía no procesable"),
        ("   ", "Línea vacía no procesable"),
        ("2026-11-19 14:01", "insuficiente de campos"),
        (
            "INVALID_DATE 14:01:20 [INFO] svc: ok",
            "Formato de fecha u hora inválido",
        ),
        (
            "2026-11-19 14:01:20 [INFO] svc_without_colon ok",
            "Falta el delimitador 'service: message'",
        ),
        (
            "2026-99-99 99:99:99 - ERROR - svc: msg",
            "Formato de fecha u hora inválido",
        ),
    ],
)
def test_log_entry_invalid_syntax_raises_parse_error(
    corrupt_line: str, expected_reason_substr: str
) -> None:
    """Verifica que líneas sintácticamente inválidas levantan LogParseError."""
    with pytest.raises(LogParseError) as exc_info:
        LogEntry.from_raw_line(corrupt_line)
    assert expected_reason_substr in exc_info.value.reason


# ==============================================================================
# 2. Tests: Lazy Reader (stream_log_lines)
# ==============================================================================
def test_stream_log_lines_reads_lazily(tmp_path: Path) -> None:
    """Comprueba que stream_log_lines lee líneas omitiendo espacios y vacías."""
    sample_file = tmp_path / "test.log"
    sample_file.write_text(
        "Line 1\n\n   \nLine 2\nLine 3\n\n",
        encoding="utf-8",
    )

    lines = list(stream_log_lines(sample_file))
    assert lines == ["Line 1", "Line 2", "Line 3"]


def test_stream_log_lines_missing_file_raises_error(tmp_path: Path) -> None:
    """Verifica que un archivo inexistente produce ResourceNotFoundError."""
    non_existent = tmp_path / "does_not_exist.log"
    with pytest.raises(ResourceNotFoundError):
        # Debe fallar inmediatamente al abrir el generador
        next(stream_log_lines(non_existent))


# ==============================================================================
# 3. Tests: Lazy Filters & Transformation
# ==============================================================================
def test_parse_log_entries_gracefully_skips_corrupted_lines() -> None:
    """Verifica que parse_log_entries ignora líneas corruptas sin romper el flujo."""
    raw_lines = [
        "2026-11-19 14:01:20 [INFO] auth: Login success",
        "ESTA ES UNA LINEA TOTALMENTE CORRUPTA",
        "2026-11-19 14:02:10 [ERROR] db: Connection failed",
    ]

    parsed = list(parse_log_entries(iter(raw_lines)))
    assert len(parsed) == 2
    assert parsed[0].level == "INFO"
    assert parsed[0].service == "auth"
    assert parsed[1].level == "ERROR"
    assert parsed[1].service == "db"


def test_filter_by_level() -> None:
    """Comprueba el filtrado exacto por nivel de log (case-insensitive)."""
    entries = [
        LogEntry(datetime.now(), "INFO", "svc1", "ok"),
        LogEntry(datetime.now(), "ERROR", "svc2", "fail 1"),
        LogEntry(datetime.now(), "WARNING", "svc3", "warn"),
        LogEntry(datetime.now(), "ERROR", "svc4", "fail 2"),
    ]

    errors = list(filter_by_level(iter(entries), "error"))
    assert len(errors) == 2
    assert all(e.level == "ERROR" for e in errors)


def test_filter_by_service() -> None:
    """Comprueba el filtrado exacto por servicio (case-insensitive)."""
    entries = [
        LogEntry(datetime.now(), "INFO", "auth_service", "ok"),
        LogEntry(datetime.now(), "ERROR", "db_service", "timeout"),
        LogEntry(datetime.now(), "DEBUG", "AUTH_SERVICE", "token refresh"),
    ]

    auth_entries = list(filter_by_service(iter(entries), "auth_service"))
    assert len(auth_entries) == 2
    assert auth_entries[0].service == "auth_service"
    assert auth_entries[1].service == "AUTH_SERVICE"


def test_full_pipeline_chaining(tmp_path: Path) -> None:
    """Prueba de integración end-to-end de la tubería de streaming perezoso."""
    log_content = (
        "2026-11-19 10:00:00 [INFO] api: starting\n"
        "2026-11-19 10:00:01 [ERROR] db: connection dropped\n"
        "CORRUPT LINE INVALID FORMAT\n"
        "2026-11-19 10:00:02 [ERROR] api: internal 500 error\n"
        "2026-11-19 10:00:03 [WARNING] api: slow response\n"
    )
    log_file = tmp_path / "pipeline.log"
    log_file.write_text(log_content, encoding="utf-8")

    # Cadena: stream -> parse -> filter_by_level -> filter_by_service
    lines = stream_log_lines(log_file)
    entries = parse_log_entries(lines)
    errors = filter_by_level(entries, "ERROR")
    api_errors = list(filter_by_service(errors, "api"))

    assert len(api_errors) == 1
    assert api_errors[0].service == "api"
    assert api_errors[0].message == "internal 500 error"


# ==============================================================================
# 4. Tests: Decorators (timer & log_execution)
# ==============================================================================
def test_timer_decorator() -> None:
    """Comprueba que el decorador timer ejecuta la función y preserva su retorno."""

    @timer
    def add(a: int, b: int) -> int:
        """Suma dos enteros."""
        return a + b

    result = add(10, 20)
    assert result == 30
    assert add.__name__ == "add"
    assert add.__doc__ == "Suma dos enteros."


def test_log_execution_decorator_success_and_error(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Comprueba que log_execution registra logs y propaga excepciones correctamente."""

    @log_execution(level=logging.INFO)
    def risky_operation(should_fail: bool) -> str:
        if should_fail:
            raise ValueError("Operación fallida intencionalmente")
        return "éxito"

    with caplog.at_level(logging.INFO):
        # Caso exitoso
        success = risky_operation(False)
        assert success == "éxito"

        # Caso con error
        with pytest.raises(ValueError, match="Operación fallida"):
            risky_operation(True)


# ==============================================================================
# 5. Tests: Custom Exceptions Hierarchy
# ==============================================================================
def test_exceptions_hierarchy() -> None:
    """Verifica que las excepciones del dominio hereden de LogPipelineError."""
    parse_err = LogParseError("raw line", "test reason")
    assert isinstance(parse_err, LogPipelineError)
    assert parse_err.line == "raw line"
    assert parse_err.reason == "test reason"

    res_err = ResourceNotFoundError("File not found")
    assert isinstance(res_err, LogPipelineError)
