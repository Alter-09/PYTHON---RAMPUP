"""async_fetch.py - Concurrent Asynchronous HTTP Fetching for Lab 05 Performance Comparison."""

import asyncio
import time
from typing import Any

import httpx

ENDPOINTS = [
    "https://jsonplaceholder.typicode.com/posts",
    "https://jsonplaceholder.typicode.com/comments",
    "https://jsonplaceholder.typicode.com/albums",
    "https://jsonplaceholder.typicode.com/photos",
    "https://jsonplaceholder.typicode.com/users",
]


async def fetch_single(
    client: httpx.AsyncClient, url: str, index: int
) -> dict[str, Any]:
    """Fetches data asynchronously from a single endpoint."""
    print(f"[{index}/{len(ENDPOINTS)}] [START] Async fetch: {url}")
    response = await client.get(url, timeout=5.0)
    response.raise_for_status()
    print(f"[{index}/{len(ENDPOINTS)}] [DONE] Async fetch: {url}")
    return response.json()  # type: ignore[no-any-return]


async def fetch_all_async() -> list[dict[str, Any]]:
    """Fetches data concurrently from all endpoints using httpx.AsyncClient and asyncio.gather."""
    start_time = time.perf_counter()
    print("--- Starting Asynchronous (Concurrent) Fetching ---")

    async with httpx.AsyncClient() as client:
        tasks = [
            fetch_single(client, url, i) for i, url in enumerate(ENDPOINTS, start=1)
        ]
        results = await asyncio.gather(*tasks)

    elapsed = time.perf_counter() - start_time
    print(
        f"\n Total ASYNCHRONOUS Execution Time: {elapsed:.4f} seconds for {len(results)} endpoints.\n"
    )
    return list(results)


if __name__ == "__main__":
    asyncio.run(fetch_all_async())
