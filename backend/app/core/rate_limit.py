"""
Simple in-memory sliding-window rate limiter.

Suitable for a single backend instance. For multiple instances use a shared
store (Redis) — documented as a limitation in docs/SECURITY_TEST_RESULTS.md.
"""
import threading
import time
from collections import defaultdict, deque

from fastapi import HTTPException, status


class RateLimiter:
    def __init__(self, max_calls: int, period_seconds: float):
        self.max_calls = max_calls
        self.period = period_seconds
        self._calls: dict[str, deque] = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key: str) -> None:
        now = time.monotonic()
        with self._lock:
            q = self._calls[key]
            while q and now - q[0] > self.period:
                q.popleft()
            if len(q) >= self.max_calls:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many requests, please slow down",
                )
            q.append(now)

    def reset(self) -> None:
        with self._lock:
            self._calls.clear()


login_limiter = RateLimiter(max_calls=10, period_seconds=60)
ai_limiter = RateLimiter(max_calls=20, period_seconds=60)
upload_limiter = RateLimiter(max_calls=10, period_seconds=60)
