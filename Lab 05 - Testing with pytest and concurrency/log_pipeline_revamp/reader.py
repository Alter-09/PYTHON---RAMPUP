import logging
from collections.abc import Generator
from pathlib import Path

from log_pipeline_revamp.errors import ResourceNotFoundError

logger_reader = logging.getLogger("log_pipeline_revamp.reader")


def stream_log_lines(file_path: Path) -> Generator[str, None, None]:
    """Lazily reads a log file line by line.

    Yields:
        str: Each non-empty stripped line from the file.
    """
    if not file_path.exists():
        logger_reader.error("Attempted to access non-existent file: %s", file_path)
        raise ResourceNotFoundError(f"File does not exist at path: {file_path}")

    logger_reader.info("Opening lazy read stream for: %s", file_path)
    with file_path.open("r", encoding="utf-8") as f:
        for line in f:
            clean_line = line.strip()
            if clean_line:
                yield clean_line
