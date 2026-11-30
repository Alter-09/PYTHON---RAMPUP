# Lab 04: Professional Tooling & API Clients

Professional streaming log processing pipeline package and robust REST API client implementation built for Python Core Intermediate (Week 4).

## Architecture & Package Design

This project evolves the streaming log analyzer into an installable, strongly-typed Python package named `log_pipeline_revamp`. It leverages lazy generator evaluation ($O(1)$ space complexity) to process large log files without memory overhead, paired with custom exception hierarchies and structured logging.

### Package Layout

```text
Lab 04 - Professional Tooling & API Clients/
├── pyproject.toml
├── README.md
├── main.py
├── api_client.py
├── tests/
│   ├── __init__.py
│   ├── test_api_client.py
│   └── test_log_pipeline.py
└── log_pipeline_revamp/
    ├── __init__.py
    ├── decorators.py
    ├── errors.py
    ├── filters.py
    ├── main.py
    ├── models.py
    └── reader.py
```

## Installation & Local Setup

1. Activate your virtual environment:
   ```bash
   .\.venv\Scripts\Activate.ps1
   ```

2. Install the package in editable mode:
   ```bash
   pip install -e .
   ```

## Usage Instructions

### 1. Execute Log Pipeline CLI
Run the package directly from your terminal:
```bash
python -m log_pipeline_revamp
```
Or use the installed console script:
```bash
log-pipeline
```

### 2. Run Main Entry Point
Run the combined demonstration script:
```bash
python main.py
```

### 3. Run REST API Client
Test external API consumption with graceful error handling:
```bash
python api_client.py
```

### 4. Run Unit Tests (Pytest)
Execute the complete unit test suite across pipeline and API client modules:
```bash
pytest -v
```

## Quality Gates & Static Code Analysis

This repository adheres strictly to professional linting and type checking standards:

- **Unit Testing (Pytest)**: `pytest`
- **Formatting (Black)**: `black --check .`
- **Linting (Ruff)**: `ruff check .`
- **Type Checking (Mypy)**: `mypy log_pipeline_revamp api_client.py main.py tests`
