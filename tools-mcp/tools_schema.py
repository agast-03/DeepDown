tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "example",
            "description": "example_description",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "example_description",
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["example_enum", "example_enum"],
                        "description": "example_description",
                    },
                },
                "required": ["example_required"],
            },
        },
    },
]