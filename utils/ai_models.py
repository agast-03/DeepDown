import os
from typing import Any, Literal

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel

load_dotenv()

ReasoningEffort = Literal["low", "medium", "high"]
ReasoningFormat = Literal["hidden", "raw", "parsed"]

ToolChoice = Literal["auto", "required", "none"]

def stream_thinking(stream, stream_reasoning:bool):

    COLOR = "\033[3;90m"
    RESET = "\033[0m"

    reasoning_chunks: list[str] = []
    content_chunks: list[str] = []

    if stream_reasoning:
        print(f"\n{COLOR}[Thinking...]\n", flush=True)

    for chunk in stream:
        delta = chunk.choices[0].delta

        # Stream reasoning tokens live
        reasoning_token = getattr(delta, "reasoning", None)
        if reasoning_token:
            reasoning_chunks.append(reasoning_token)
            if stream_reasoning:
                print(reasoning_token, end="", flush=True)

        # Collect structured JSON tokens in the background
        if delta.content:
            content_chunks.append(delta.content)

    if stream_reasoning:
        print(f"\n\n[Done Thinking]{RESET}\n", flush=True)

    reasoning = "".join(reasoning_chunks) if reasoning_chunks else None
    raw_output = "".join(content_chunks) or "{}"

    return (reasoning,raw_output)



def ai_model[T: BaseModel](
    messages: list[dict[str, Any]],
    temp: float,
    response_format: type[T],
    reasoning_effort: ReasoningEffort | None = None,
    reasoning_format: ReasoningFormat | None = None,
    stream_reasoning: bool = True,
) -> dict[str, Any]:
    client = Groq(
        api_key=os.environ.get("GROQ_API_KEY"),
    )

    schema = response_format.model_json_schema()
    schema["additionalProperties"] = False
    for definition in schema.get("$defs", {}).values():
        definition["additionalProperties"] = False

    stream = client.chat.completions.create(
        messages=messages,
        model="openai/gpt-oss-120b",
        temperature=temp,
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": response_format.__name__,
                "strict": True,
                "schema": schema,
            },
        },
        reasoning_effort=reasoning_effort,
        reasoning_format=reasoning_format,
        stream=True,
    )

    (reasoning,raw_output) = stream_thinking(stream=stream, stream_reasoning=stream_reasoning)


    # Validate with Pydantic and convert to dict so `output` is a real dict
    parsed_output = response_format.model_validate_json(raw_output).model_dump()

    return {"reasoning": reasoning, "output": parsed_output}

def select_tool(
    messages: list[dict[str, Any]],
    tools_schema: dict[str, Any],
    tool_choice: ToolChoice,
):

    client = Groq(
        api_key=os.environ.get("GROQ_API_KEY"),
    )

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=messages,
        tools=tools_schema,
        tool_choice=tool_choice, 
        temperature=0.2,
        reasoning_effort="medium",
    )

    response_message = response.choices[0].message
    tool_calls = response_message.tool_calls

    return (response_message, tool_calls)