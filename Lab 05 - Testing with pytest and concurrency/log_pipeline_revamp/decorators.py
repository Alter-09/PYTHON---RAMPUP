import functools
import logging
import time
from typing import Any, Callable, TypeVar

F = TypeVar("F", bound=Callable[..., Any])


def timer(func: F) -> F:
    """Decorator to measure function execution time using logging."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger = logging.getLogger(func.__module__)
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start_time
        logger.info(
            "Function '%s' executed in %.4f seconds.", func.__qualname__, elapsed
        )
        return result

    return wrapper  # type: ignore[return-value]


def log_execution(level: int = logging.DEBUG) -> Callable[[F], F]:
    """Parameterized decorator to log function calls and their arguments."""

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            logger = logging.getLogger(func.__module__)
            logger.log(
                level,
                "Executing %s | args=%s kwargs=%s",
                func.__qualname__,
                args,
                kwargs,
            )
            try:
                result = func(*args, **kwargs)
                logger.log(level, "%s completed successfully.", func.__qualname__)
                return result
            except Exception as e:
                logger.error(
                    "Error during execution of %s: %s",
                    func.__qualname__,
                    e,
                    exc_info=True,
                )
                raise

        return wrapper  # type: ignore[return-value]

    return decorator
