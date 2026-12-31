tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "get_datetime",
            "description": "Get the current, past, or future date and time for a given US timezone.",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone_name": {
                        "type": "string",
                        "enum": [
                            "America/New_York",
                            "America/Chicago",
                            "America/Denver",
                            "America/Los_Angeles",
                            "UTC",
                        ],
                        "description": "The US IANA timezone name (Eastern, Central, Mountain, Pacific) or UTC.",
                    },
                    "days_offset": {
                        "type": "integer",
                        "description": "Days to shift from current time. Use negative numbers for past dates (e.g., -1 for yesterday, -7 for a week ago) and 0 for today.",
                    },
                    "hours_offset": {
                        "type": "integer",
                        "description": "Hours to shift from current time. Use negative numbers for past times (e.g., -5 for 5 hours ago) and 0 for now.",
                    },
                },
                "required": ["timezone_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": (
                "Search the web via DuckDuckGo for up-to-date information, articles, "
                "market reports, and sources. Use short, keyword-focused queries."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Concise search query (e.g., 'global AI agents market size 2026').",
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Number of search results to return (1 to 10). Defaults to 5.",
                    },
                    "timelimit": {
                        "type": "string",
                        "enum": ["d", "w", "m", "y"],
                        "description": (
                            "Optional freshness filter: 'd' (past day), 'w' (past week), "
                            "'m' (past month), 'y' (past year). Omit for all-time results."
                        ),
                    },
                    "region": {
                        "type": "string",
                        "description": "Region/language code such as 'us-en', 'uk-en', or 'wt-wt' (worldwide). Defaults to 'us-en'.",
                    },
                },
                "required": ["query"],
            },
        },
    }

]