"""test_filters - Unit test for filters and pipeline appends"""

import pytest
from log_pipeline_revamp.filters import(
    aggregate_errors_by_service,
    filter_by_level,
)
from log_pipeline_revamp.models import LogEntry

def test_filter_by_level_returns_only_errors(
    sample_log_entries: list[LogEntry],
) -> None:
    """Verifies filter_by_level correct ERROR registers extraction."""
    errors = list(filter_by_level(sample_log_entries, "ERROR"))
    assert len(errors) == 2
    assert all (entry.level == "ERROR" for entry in errors)

def test_filter_by_level_empty_input() -> None:
    """Border case: verifies that an empty list returns an empty generator"""
    result = list(filter_by_level([], "ERROR"))
    assert result == []

@pytest.mark.parametrize(
    "target_level, expected_count",
    [
        ("INFO", 1),
        ("ERROR", 2),
        ("WARNING", 1),
        ("DEBUG", 0),
    ]
)

def test_filter_by_level_parametrized(
    sample_log_entries: list[LogEntry],
    target_level: str,
    expected_count: int
) -> None:
    """Parametrized test for filtering validation in all of the existing levels."""
    filtered = list(filter_by_level(sample_log_entries, target_level))
    assert len(filtered) == expected_count

# =========================================================
# Function built via TDD method (RED -> GREEN -> REFACTOR) 
# =========================================================

    #Arrange
def test_aggregate_errors_by_service (
    sample_log_entries: list[LogEntry],
) ->  None:
    """TDD test: groups and counts ERROR totals in each service."""

    #Act
    summary  = aggregate_errors_by_service(sample_log_entries)

    #Assert
    assert summary == {"db_service": 1, "payment_gateway": 1}
    assert "auth_service" not in summary
