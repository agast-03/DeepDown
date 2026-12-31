import json
import os
from groq import Groq
from dotenv import load_dotenv
import requests

from urllib.parse import urlunparse


load_dotenv()

# Initialize the Groq client (reads GROQ_API_KEY from environment automatically)
client = Groq(
    api_key=os.environ.get("GROQ_API_KEY"),
)

# ==========================================
# STEP 1: Create your Python tool functions
# ==========================================
def get_current_weather(location: str, unit: str = "celsius") -> str:
    """Fetch real-time weather for a city using Open-Meteo (no API key needed)."""
    base_domain = "open-meteo.com"

    # 1. Geocoding host: geocoding-api + .open-meteo.com
    geo_host = "geocoding-api." + base_domain
    geo_url = urlunparse(("https", geo_host, "/v1/search", "", "", ""))
    geo_response = requests.get(
        geo_url,
        params={"name": location, "count": 1},
        timeout=10,
    )
    geo_response.raise_for_status()
    geo_res = geo_response.json()

    if not geo_res.get("results"):
        return json.dumps({"error": f"Could not find coordinates for {location}"})

    lat = geo_res["results"][0]["latitude"]
    lon = geo_res["results"][0]["longitude"]
    resolved_name = geo_res["results"][0]["name"]

    # 2. Forecast host: api + .open-meteo.com [0.1.3]
    weather_host = "api." + base_domain
    weather_url = urlunparse(("https", weather_host, "/v1/forecast", "", "", ""))
    temp_unit = "fahrenheit" if unit.lower() == "fahrenheit" else "celsius"
    weather_response = requests.get(
        weather_url,
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
            "temperature_unit": temp_unit,
        },
        timeout=10,
    )
    weather_response.raise_for_status()
    weather_res = weather_response.json()

    current = weather_res.get("current", {})

    return json.dumps({
        "location": resolved_name,
        "temperature": current.get("temperature_2m"),
        "unit": temp_unit,
        "humidity_percent": current.get("relative_humidity_2m"),
        "wind_speed_kmh": current.get("wind_speed_10m"),
    })

def calculate(expression: str) -> str:
    """Safely evaluate a basic math expression."""
    allowed_chars = set("0123456789+-*/(). ")
    if not all(char in allowed_chars for char in expression):
        return json.dumps({"error": "Invalid characters in expression"})
    try:
        return json.dumps({"result": eval(expression)})
    except Exception as e:
        return json.dumps({"error": str(e)})

# Map function names to their callable implementations
AVAILABLE_TOOLS = {
    "get_current_weather": get_current_weather,
    "calculate": calculate,
}

# ==========================================
# STEP 2: Define the JSON Schemas for Groq
# ==========================================
tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "Get the current weather for a given city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "The city name, e.g., Kathmandu or Tokyo",
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "Temperature unit",
                    },
                },
                "required": ["location"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate a mathematical expression.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "The math expression to evaluate, e.g., '25 * 4 + 10'",
                    }
                },
                "required": ["expression"],
            },
        },
    },
]

# ==========================================
# STEP 3: Run the Tool-Calling Loop
# ==========================================
def run_agent(user_prompt: str):
    messages = [
        {"role": "system", "content": "You are a helpful assistant with access to tools."},
        {"role": "user", "content": user_prompt},
    ]

    print("Messages Before LLM,", messages)
    print('\n')

    # First API call: Send prompt + tool schemas to Groq
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=messages,
        tools=tools_schema,
        tool_choice="auto",  # Let the model decide whether to call a tool
    )


    response_message = response.choices[0].message
    tool_calls = response_message.tool_calls

    print("Response Message by Model: ",response_message)
    print("\n")
    print("Tool calls (Selected Tools): ",tool_calls)
    print("\n")

    # # Check if the model decided to call any tools
    if tool_calls:
        # Append the assistant's tool-call request message to history
        messages.append(response_message)
        print("Messages after LLM choose tool,", messages)
        print("\n")

        # Execute every tool requested (supports parallel tool calls)
        for tool_call in tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)
            
            print(f"[Calling Tool] {function_name} with args: {function_args}")
            
            # Run the local Python function
            function_to_call = AVAILABLE_TOOLS[function_name]
            print("Function to call from available tools", function_to_call)
            print("\n")
            tool_result = function_to_call(**function_args)
            print(f"Tool result with by calling {function_to_call}, Result: ", tool_result)
            print("\n")

            # Append the tool's output with role="tool" and matching tool_call_id
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": function_name,
                "content": str(tool_result),
            })
        
        print("Messages after tool use,", messages)
        print("\n")

        # Second API call: Send tool results back so the model can write the final answer
        final_response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=messages,
        )
        return final_response.choices[0].message.content

    return response_message.content

# Test with a query requiring multiple tools
query = input("Ask Anything >> ")
print(run_agent(f"{query}"))
