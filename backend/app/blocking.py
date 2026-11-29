"""Bounded thread pool for the few SDKs that are unavoidably synchronous.

`google-genai` and `ddgs` are blocking. Running them on the event loop's default
executor lets a hung socket occupy a worker indefinitely, because
`asyncio.wait_for` cancels the *await*, not the underlying thread. A dedicated,
explicitly sized pool keeps the async pipeline predictable.
"""

from __future__ import annotations

import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Callable, TypeVar

T = TypeVar("T")

_BLOCKING_POOL = ThreadPoolExecutor(
    max_workers=8,
    thread_name_prefix="stylist-blocking",
)


async def run_blocking(fn: Callable[..., T], *args: Any, timeout: float) -> T:
    """Run a synchronous callable in the bounded pool, bounded by `timeout`."""
    loop = asyncio.get_running_loop()
    return await asyncio.wait_for(
        loop.run_in_executor(_BLOCKING_POOL, fn, *args),
        timeout=timeout,
    )
