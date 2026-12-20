from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass(slots=True)
class EchoScheduler:
    """One-echo-per-day pacing, with optional post-Act-III memory flood."""

    seconds_per_day: int = 24 * 60 * 60

    def next_available_at(self, last_completed_at: datetime | None) -> datetime | None:
        if last_completed_at is None:
            return None
        return last_completed_at + timedelta(seconds=self.seconds_per_day)

    def is_available(
        self,
        now: datetime,
        last_completed_at: datetime | None,
        *,
        memory_flood_unlocked: bool = False,
    ) -> bool:
        if memory_flood_unlocked:
            return True
        nxt = self.next_available_at(last_completed_at)
        return nxt is None or now >= nxt

    def seconds_until_available(
        self,
        now: datetime,
        last_completed_at: datetime | None,
        *,
        memory_flood_unlocked: bool = False,
    ) -> int:
        if memory_flood_unlocked:
            return 0
        nxt = self.next_available_at(last_completed_at)
        if nxt is None:
            return 0
        remaining = (nxt - now).total_seconds()
        return max(0, int(remaining))
