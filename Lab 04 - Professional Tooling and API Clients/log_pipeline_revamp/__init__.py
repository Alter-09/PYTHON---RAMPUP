"""log_pipeline_revamp package.

Professional streaming log processing pipeline package.
"""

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
from log_pipeline_revamp.main import run_cli_pipeline
from log_pipeline_revamp.models import LogEntry
from log_pipeline_revamp.reader import stream_log_lines

__all__ = [
    "LogPipelineError",
    "LogParseError",
    "ResourceNotFoundError",
    "LogEntry",
    "timer",
    "log_execution",
    "stream_log_lines",
    "parse_log_entries",
    "filter_by_level",
    "filter_by_service",
    "run_cli_pipeline",
]
