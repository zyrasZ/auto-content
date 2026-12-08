"""Rate limiting & persistent global daily AI quota controls."""

from collections import defaultdict, deque
from datetime import date, datetime, timezone
import threading
import time

from sqlalchemy.orm import Session


class SlidingWindowRateLimiter:
    """Thread-safe per-key sliding-window rate limiter."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str, limit: int, window_seconds: int) -> bool:
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            q = self._hits[key]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= limit:
                return False
            q.append(now)
            return True

    def remaining(self, key: str, limit: int, window_seconds: int) -> int:
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            q = self._hits[key]
            while q and q[0] <= cutoff:
                q.popleft()
            return max(0, limit - len(q))

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


ai_ip_limiter = SlidingWindowRateLimiter()
image_tools_ip_limiter = SlidingWindowRateLimiter()
_memory_daily_lock = threading.Lock()
_memory_daily_counts: dict[str, int] = {}


def _utc_today_key() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def check_and_consume_daily_ai_quota(db: Session | None, daily_limit: int) -> bool:
    """Persistently consume 1 unit from the global UTC-day AI budget."""
    today = _utc_today_key()
    if db is None:
        with _memory_daily_lock:
            current = _memory_daily_counts.get(today, 0)
            if current >= daily_limit:
                return False
            _memory_daily_counts[today] = current + 1
            return True

    from app.models.creator import AIDailyUsage

    row = db.get(AIDailyUsage, date.fromisoformat(today))
    if row is None:
        row = AIDailyUsage(usage_date=date.fromisoformat(today), request_count=0)
        db.add(row)
        db.flush()

    if row.request_count >= daily_limit:
        return False

    row.request_count += 1
    db.commit()
    return True


def get_daily_ai_usage(db: Session | None) -> int:
    today = _utc_today_key()
    if db is None:
        with _memory_daily_lock:
            return _memory_daily_counts.get(today, 0)

    from app.models.creator import AIDailyUsage

    row = db.get(AIDailyUsage, date.fromisoformat(today))
    return row.request_count if row is not None else 0
