import time
from datetime import datetime, timedelta, timezone

from constants import BUD_ORDER


def now_ms():
    return int(time.time() * 1000)


def normalize_ts(ts):
    if ts is None:
        return None
    if isinstance(ts, (int, float)):
        return int(ts * 1000) if ts < 1e12 else int(ts)
    return int(ts)


def get_today_start_ms(reference_ms=None):
    ref = datetime.fromtimestamp((reference_ms or now_ms()) / 1000, tz=timezone.utc)
    start = ref.replace(hour=0, minute=0, second=0, microsecond=0)
    return int(start.timestamp() * 1000)


def get_next_daily_reset_ms(reference_ms=None):
    return get_today_start_ms(reference_ms) + 24 * 60 * 60 * 1000


def get_first_monday_start_for_timestamp(ms):
    dt = datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
    first = datetime(dt.year, dt.month, 1, tzinfo=timezone.utc)
    diff = (0 - first.weekday()) % 7
    return int((first + timedelta(days=diff)).timestamp() * 1000)


def get_next_first_monday(ms):
    dt = datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
    year = dt.year + (1 if dt.month == 12 else 0)
    month = 1 if dt.month == 12 else dt.month + 1
    first = datetime(year, month, 1, tzinfo=timezone.utc)
    diff = (0 - first.weekday()) % 7
    return int((first + timedelta(days=diff)).timestamp() * 1000)


def get_daily_bud_box_type(ms):
    days_since_epoch = int(ms // (1000 * 60 * 60 * 24)) + 2
    return BUD_ORDER[days_since_epoch % len(BUD_ORDER)]


def get_magic_mushroom_time_seconds(island_type):
    times = {
        "basic": 48 * 60 * 60,
        "petal_paradise": 36 * 60 * 60,
        "desert": 24 * 60 * 60,
        "volcano": 22 * 60 * 60,
    }
    return times.get(island_type, 48 * 60 * 60)
