"""Custom Exception Classes for the log_pipeline_revamp Package."""


class LogPipelineError(Exception):
    """Base exception for all errors in the log_pipeline_revamp package."""

    pass


class LogParseError(LogPipelineError):
    """Raised when a log line has an invalid syntactic format."""

    def __init__(self, line: str, reason: str) -> None:
        self.line = line
        self.reason = reason
        super().__init__(f"Failed to parse log line '{line}': {reason}")


class ResourceNotFoundError(LogPipelineError):
    """Raised when the log file does not exist on the filesystem."""

    pass
