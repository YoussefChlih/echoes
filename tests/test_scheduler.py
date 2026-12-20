from datetime import datetime, timedelta, timezone

from echoes_core.scheduler import EchoScheduler


def test_scheduler_blocks_until_next_day():
    sched = EchoScheduler()
    last = datetime(2026, 11, 29, 9, 0, tzinfo=timezone.utc)
    now = last + timedelta(hours=23)
    assert sched.is_available(now, last) is False
    assert sched.seconds_until_available(now, last) > 0


def test_scheduler_allows_after_day_or_memory_flood():
    sched = EchoScheduler()
    last = datetime(2026, 11, 29, 9, 0, tzinfo=timezone.utc)
    now = last + timedelta(days=1)
    assert sched.is_available(now, last) is True
    assert sched.is_available(last, last, memory_flood_unlocked=True) is True
