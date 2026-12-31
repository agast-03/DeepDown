import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from ddgs import DDGS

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

def web_search(
    query: str,
    max_results: int = 5,
    timelimit: str | None = None,
    region: str = "us-en",
) -> str:
    """Search the web using ddgs and return structured JSON results."""
    try:
        # Use backend="auto" (default) so ddgs falls back across engines if DuckDuckGo rate-limits
        results = DDGS().text(
            query=query,
            region=region,
            timelimit=timelimit,
            max_results=max_results,
            backend="auto",
        )
        formatted = [
            {
                "title": r.get("title", ""),
                "url": r.get("href", ""),
                "snippet": r.get("body", ""),
            }
            for r in results
        ]
        return json.dumps({"query": query, "results": formatted})
    except Exception as e:
        return json.dumps({"query": query, "error": str(e), "results": []})
