"""sync_fetch.py - Sequential Synchronous HTTP Fetching for Lab 05 Performance Comparison."""

import time
import requests

ENDPOINTS = [
    "https://jsonplaceholder.typicode.com/posts",
    "https://jsonplaceholder.typicode.com/comments",
    "https://jsonplaceholder.typicode.com/albums",
    "https://jsonplaceholder.typicode.com/photos",
    "https://jsonplaceholder.typicode.com/users",
]


def fetch_all_sync() -> list[dict]:
    """Fetches data sequentially from all endpoints using requests.Session."""
    session = requests.Session()
    results = []
    start_time = time.perf_counter()

    print("--- Starting Synchronous (Sequential) Fetching ---")
    for index, url in enumerate(ENDPOINTS, start=1):
        print(f"[{index}/{len(ENDPOINTS)}] Fetching: {url}")
        response = session.get(url, timeout=5.0)
        response.raise_for_status()
        data = response.json()
        results.append(data)

    elapsed = time.perf_counter() - start_time
    print(f"\n Total SYNCHRONOUS Execution Time: {elapsed:.4f} seconds for {len(results)} endpoints.\n")
    return results


if __name__ == "__main__":
    fetch_all_sync()
