from __future__ import annotations

import time
from typing import Callable, TypeVar

T = TypeVar("T")


def retry_with_backoff(
    fn: Callable[[], T],
    *,
    max_attempts: int = 4,
    base_delay_s: float = 0.5,
    max_delay_s: float = 6.0,
) -> T:
    attempt = 0
    delay = base_delay_s
    last_err: Exception | None = None

    while attempt < max_attempts:
        try:
            return fn()
        except Exception as e:  # noqa: BLE001
            last_err = e
            attempt += 1
            if attempt >= max_attempts:
                break
            time.sleep(delay)
            delay = min(delay * 2, max_delay_s)

    assert last_err is not None
    raise last_err
