import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

def get_datetime(
    timezone_name: str = "America/New_York",
    days_offset: int = 0,
    hours_offset: int = 0
) -> str:
    """Get current, past, or future date and time in a specified timezone."""
    try:
        tz = ZoneInfo(timezone_name)
    except Exception:
        tz = ZoneInfo("America/New_York")
        timezone_name = "America/New_York"

    target_dt = datetime.now(tz) + timedelta(days=days_offset, hours=hours_offset)

    return json.dumps({
        "datetime_iso": target_dt.isoformat(),
        "date": target_dt.strftime("%Y-%m-%d"),
        "time": target_dt.strftime("%H:%M:%S"),
        "day_of_week": target_dt.strftime("%A"),
        "timezone": timezone_name,
        "offset_applied": {"days": days_offset, "hours": hours_offset}
    })
