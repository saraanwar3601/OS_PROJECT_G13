"""
utils.py - small shared helpers used by every layer of YouthVital.

AI Usage: generated with Claude (Anthropic) from the group's prompt, reviewed by the group.
"""
from datetime import date, datetime, timedelta

DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M"

# Set to False if you do not want the console trace messages.
TRACE_ENABLED = True


def trace(owner, method, detail=""):
    """Print which class/method was called (assignment task 7 requirement)."""
    if not TRACE_ENABLED:
        return
    name = owner if isinstance(owner, str) else type(owner).__name__
    msg = f"[{name}] {method}()"
    if detail:
        msg += f" -> {detail}"
    print(msg)


def today_str():
    return date.today().strftime(DATE_FORMAT)


def parse_date(value):
    """Return a date object or raise ValueError with a friendly message."""
    try:
        return datetime.strptime(str(value).strip(), DATE_FORMAT).date()
    except ValueError:
        raise ValueError("Date must be in the format YYYY-MM-DD (e.g. 2026-12-01).")


def parse_time(value):
    """Return (hour, minute) or raise ValueError with a friendly message."""
    try:
        t = datetime.strptime(str(value).strip(), TIME_FORMAT)
        return t.hour, t.minute
    except ValueError:
        raise ValueError("Time must be in 24-hour format HH:MM (e.g. 07:30).")


def last_n_dates(n, end=None):
    """List of the last n dates (oldest first) as strings, ending today."""
    end_date = parse_date(end) if end else date.today()
    return [(end_date - timedelta(days=i)).strftime(DATE_FORMAT) for i in range(n - 1, -1, -1)]


def clamp(value, low=0.0, high=100.0):
    return max(low, min(high, value))


def to_int(value, field, low=None, high=None):
    """Convert form text to int with range checking."""
    try:
        number = int(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError(f"{field} must be a whole number.")
    if low is not None and number < low:
        raise ValueError(f"{field} must be at least {low}.")
    if high is not None and number > high:
        raise ValueError(f"{field} must be at most {high}.")
    return number


def check_day(value):
    """Validate a YYYY-MM-DD day that is not in the future. Returns the cleaned string."""
    value = str(value or today_str()).strip()
    if parse_date(value) > date.today():
        raise ValueError("Date cannot be in the future - you can only log today or past days.")
    return value
