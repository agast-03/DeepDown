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
    }
]