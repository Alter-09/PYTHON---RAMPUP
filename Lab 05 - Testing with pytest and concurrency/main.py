"""main.py - Interactive CLI Interface for Lab 05 (Testing with pytest & Concurrency).

Allows interactive rehearsal and benchmarking of all modules:
1. Streaming Log Pipeline & Demo Log Generation (log_pipeline_revamp)
2. REST ApiClient (Session Reuse & Error Handling)
3. Concurrency Benchmark: Sync vs Async Fetching
4. Programmatic Pytest Test Suite Runner
"""

import asyncio
import logging
import sys
import time
from pathlib import Path

# Logging basic config
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("Lab05.CLI")


def display_menu() -> None:
    """Displays the interactive main menu options."""
    print("\n" + "=" * 64)
    print(" LAB 05: INTERACTIVE CLI REHEARSAL BENCH & TOOLKIT")
    print("=" * 64)
    print(" [1]  Run Log Pipeline (Generate Demo Logs & Filter Errors)")
    print(" [2]  Run REST ApiClient (Session Reuse & Error Handling)")
    print(" [3]  Run Concurrency Benchmark (Sync vs Async Fetching)")
    print(" [4]  Run Automated Pytest Suite (All Unit Tests)")
    print(" [5]  Exit")
    print("=" * 64)


def run_log_pipeline_demo() -> None:
    """Generates demo logs via generate_logs.py and runs log_pipeline_revamp.main."""
    print("\n--- [1] STREAMING LOG PIPELINE & DEMO LOG GENERATION ---")
    try:
        from log_pipeline_revamp.main import main as pipeline_main
    except ImportError:
        print(
            " Could not import log_pipeline_revamp. "
            "Ensure 'pip install -e .' is executed."
        )
        return

    sample_path = Path("sample_lab05.log")
    pipeline_main(log_path=sample_path, line_count=50)


def run_api_client_demo() -> None:
    """Demonstrates ApiClient REST requests with error handling."""
    print("\n--- [2] REST API CLIENT DEMONSTRATION ---")
    try:
        from api_client import ApiClient, ApiError
    except ImportError:
        print(" Could not import ApiClient from api_client.py.")
        return

    with ApiClient(base_url="https://jsonplaceholder.typicode.com", timeout=5.0) as client:
        try:
            print("\n Fetching valid endpoint '/posts/1':")
            data = client.get_post_by_id(1)
            print(
                f"    Response Received -> ID: {data.get('id')}, "
                f"Title: '{data.get('title')}'"
            )

            print("\n🔹 Testing Error Handling on Invalid Endpoint '/posts/999999':")
            client.get_post_by_id(999999)
        except ApiError as err:
            print(
                f"    ApiError Handled Gracefully! "
                f"Status Code: {err.status_code} | Msg: {err.message}"
            )


def run_concurrency_benchmark() -> None:
    """Runs and compares synchronous vs asynchronous HTTP fetching."""
    print("\n--- [3] CONCURRENCY BENCHMARK: SYNC VS ASYNC ---")

    sync_elapsed = 0.0
    try:
        from sync_fetch import fetch_all_sync

        t0 = time.perf_counter()
        fetch_all_sync()
        sync_elapsed = time.perf_counter() - t0
    except Exception as e:
        print(f" Error executing sync_fetch: {e}")

    async_elapsed = 0.0
    try:
        from async_fetch import fetch_all_async

        t0 = time.perf_counter()
        asyncio.run(fetch_all_async())
        async_elapsed = time.perf_counter() - t0
    except Exception as e:
        print(f" Error executing async_fetch: {e}")

    if sync_elapsed > 0 and async_elapsed > 0:
        speedup = sync_elapsed / async_elapsed
        print("\n" + " BENCHMARK RESULTS " + "-" * 40)
        print(f"   Synchronous  Time: {sync_elapsed:.4f} seconds")
        print(f"  Asynchronous Time: {async_elapsed:.4f} seconds")
        print(f"  Speedup Factor   : {speedup:.2f}x faster with asyncio!")
        print("-" * 60)


def run_pytest_suite() -> None:
    """Executes the test suite programmatically using pytest."""
    print("\n--- [4] PROGRAMMATIC PYTEST SUITE ---")
    try:
        import pytest

        tests_dir = Path(__file__).resolve().parent / "tests"
        print(f" Invoking pytest on '{tests_dir}'...\n")
        exit_code = pytest.main(["-v", str(tests_dir)])
        if exit_code == 0:
            print("\n ALL TESTS PASSED SUCCESSFULLY!")
        else:
            print(f"\n PYTEST FINISHED WITH EXIT CODE: {exit_code}")
    except ImportError:
        print(" pytest is not installed in the current environment.")


def main() -> None:
    """Interactive loop entry point."""
    while True:
        display_menu()
        choice = input("Select an option [1-5]: ").strip()

        if choice == "1":
            run_log_pipeline_demo()
        elif choice == "2":
            run_api_client_demo()
        elif choice == "3":
            run_concurrency_benchmark()
        elif choice == "4":
            run_pytest_suite()
        elif choice == "5":
            print(
                "\n Exiting Lab 05 Rehearsal CLI. "
            )
            sys.exit(0)
        else:
            print("\n Invalid choice. Please enter a number between 1 and 5.")

        input("\nPress ENTER to return to the main menu...")


if __name__ == "__main__":
    main()
