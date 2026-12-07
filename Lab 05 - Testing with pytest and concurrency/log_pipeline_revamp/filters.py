import logging
from collections.abc import Generator, Iterable, Iterator

from log_pipeline_revamp.errors import LogParseError
from log_pipeline_revamp.models import LogEntry

logger_filters = logging.getLogger("log_pipeline_revamp.filters")


def parse_log_entries(lines: Iterator[str]) -> Generator[LogEntry, None, None]:
    """Converts a stream of raw text lines into a lazy stream of LogEntry objects."""
    for line in lines:
        try:
            yield LogEntry.from_raw_line(line)
        except LogParseError as err:
            logger_filters.warning("Skipping corrupted line in pipeline: %s", err)


def filter_by_level(
    entries: Iterable[LogEntry], level: str
) -> Generator[LogEntry, None, None]:
    """Filters a lazy stream of LogEntry objects, keeping only the specified level."""
    target_level = level.upper()
    for entry in entries:
        if entry.level == target_level:
            yield entry


def filter_by_service(
    entries: Iterator[LogEntry], service_name: str
) -> Generator[LogEntry, None, None]:
    """Filters a lazy stream of LogEntry objects by exact service name."""
    target_service = service_name.lower()
    for entry in entries:
        if entry.service.lower() == target_service:
            yield entry

def aggregate_errors_by_service(
    entries: Iterable[LogEntry]
) -> dict[str, int]:
    """Aggregates ERROR log counts by service name from an iterable of LogEntry."""
    from collections import Counter
    errors = filter_by_level(entries, "ERROR")
    return dict(Counter(entry.service for entry in errors))
    