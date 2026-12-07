# Lab 05: Testing with pytest & Concurrency

Automated unit test suite with `pytest` (fixtures, `@pytest.mark.parametrize`, `conftest.py`, `unittest.mock`, and TDD) paired with a synchronous vs. asynchronous HTTP fetching benchmark (`requests` vs. `httpx.AsyncClient` + `asyncio.gather`).

## Project Layout

```text
Lab 05 - Testing with pytest and concurrency/
├── pyproject.toml
├── README.md
├── main.py                  # Interactive CLI for pipeline, API client, benchmark, and pytest
├── api_client.py            # Resilient REST client with requests.Session and ApiError
├── sync_fetch.py            # Sequential HTTP fetching (requests.Session)
├── async_fetch.py           # Concurrent HTTP fetching (httpx.AsyncClient + asyncio.gather)
├── log_pipeline_revamp/     # Streaming log pipeline package
└── tests/
    ├── conftest.py          # Shared pytest fixtures (sample_log_entries)
    ├── test_models.py       # LogEntry parsing & validation edge cases
    ├── test_filters.py      # Filter & TDD aggregation tests
    └── test_api_client.py   # Mocked ApiClient tests (200, 404, 500, timeout 408)
```

## Running the Project & Tests

1. **Run the unit test suite** (all 16 tests, network-isolated via `unittest.mock`):
   ```bash
   pytest -v
   ```
2. **Run the interactive CLI toolkit**:
   ```bash
   python main.py
   ```
3. **Run the concurrency scripts directly**:
   ```bash
   python sync_fetch.py
   python async_fetch.py
   ```

## Concurrency Benchmark: `sync_fetch.py` vs `async_fetch.py`

Measured across 5 JSONPlaceholder endpoints (`/posts`, `/comments`, `/albums`, `/photos`, `/users`):

| Mode | Implementation | Measured Time |
| :--- | :--- | :---: |
| **Synchronous** | `requests.Session` (sequential) | `1.9282 s` |
| **Asynchronous** | `httpx.AsyncClient` + `asyncio.gather` | `1.4063 s` |

`async_fetch.py` completed in **1.4063 s** (~**1.37x faster** than the sequential `1.9282 s` run) because all 5 HTTP requests overlap their network wait time concurrently instead of waiting one-by-one.

## Trade-off Analysis: Threads vs `asyncio` (and `multiprocessing`)

- **I/O-bound workloads (HTTP calls, database queries, file/socket I/O)**:
  - **`asyncio` wins** when you have many concurrent I/O operations and async-compatible libraries (`httpx`, `aiohttp`, `asyncpg`). It runs on a single thread with an event loop, avoiding OS thread-creation overhead and context-switching costs while scaling to thousands of concurrent connections.
  - **`threading` wins** when you must use blocking/synchronous libraries (e.g., `requests`, legacy DB drivers) that do not support `async`/`await`, or when integrating with synchronous frameworks. Python's GIL is released during blocking I/O, so threads still overlap network wait time, though with higher memory and context-switch overhead than `asyncio`.
- **CPU-bound workloads (heavy math, image processing, compression, parsing)**:
  - **Neither `asyncio` nor `threading` speeds up pure Python CPU work**: `asyncio` blocks the event loop on CPU work, and `threading` is serialized by the GIL.
  - **`multiprocessing` wins** for CPU-bound tasks because each process has its own Python interpreter and GIL, enabling true parallel execution across multiple CPU cores.

## TDD Cycle (RED → GREEN → REFACTOR)

- **Feature**: `aggregate_errors_by_service` in `log_pipeline_revamp/filters.py`.
- **RED**: Wrote `test_aggregate_errors_by_service` in `tests/test_filters.py` first and observed it fail before implementation.
- **GREEN**: Implemented `aggregate_errors_by_service` to count `ERROR` entries per service.
- **REFACTOR**: Kept the function pure (accepting an `Iterator[LogEntry]` and returning `dict[str, int]`) so it composes cleanly with the lazy pipeline.
