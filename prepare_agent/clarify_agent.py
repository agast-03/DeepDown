from pydantic import BaseModel, Field
import json

from agent_state.state import State
from utils.ai_models import ai_model
from utils.ai_models import select_tool
from tools_mcp.tools_directory import TOOLS_DIRECTORY
from tools_mcp.tools_schema import tools_schema


class QuestionItems(BaseModel):
    question: str = Field(description="Question for clarification")
    options: list[str] = Field(description="List of answer options to get clarification")

class Questions(BaseModel):
    questions: list[QuestionItems]


class ClarifyAgent:
    def __init__(self, state: State):
        self.state = state

    def analyse_query(self):
        SYSTEM_PROMPT = """You are a researcher who has 30 years of research experience.
        Your task is to analyse the given topic deeply and come up with questions need to aks user to get more clarification on there research topic.
        """

        USER_PROMPT = f"""
        <Task>
        Analyse this query and list what are the required infos. Make sure to give
        output in JSON format, not in any other format, and with no unnecessary text:

        Remember that you are asking question back to human we want to research on topic
        That means questions should only to clarify what exactly they want to research on.

        Use the tool results to understand the topic and identify what information
        is already available.

        Do not ask questions that the original query or tool results already answer.

        If tool results are relevant, use them to make your clarification questions
        more specific and useful.

        If tool results are empty, irrelevant, outdated, or conflicting, identify
        the information gap and ask only questions that help resolve it.

        Do not treat search snippets as verified facts.

        </Task>

        Before generating questions here is how to THINK:

        <Thinking>
        Think through this step by step for this user query {self.state.user_query}:
        1. What exactly does the user want to research?
        2. Is this a confusing question same world or sentence which can have different meaning or sense?
        3. What information is already specified and where is the gap in user query?
        4. What important information is missing or ambiguous?
        5. Which questions would most improve the research scope and fill those gaps?
        5. Ask only those questions which is most relevent and give me clarification.
        </Thinking>

        <Warning>
        Warning-1 : Don't aks question more than five: Question Limit is: 0 to 5
        Warning-2 : It is not nessary to ask all 5 questions according to user topic
        pick number of question.
        Warning-3 : I don't want this '\n' I want output in pure json format.
        Warning-4 : If there a confusing word or query user ask:
            Example: Apple -> It can be fruit or Tech, Bank -> It can be river or money
            for that look for the context aorund and and try to make a sense of it.
            If you still get consfused aks user about it.
        </Warning>
        """

        TEMP = 0.7

        tools_messages = [
            {
                "role": "system",
                "content": (
                    "You are a precise tool-selection agent. Your sole responsibility is "
                    "to determine which available tools are necessary to fulfill the user's request "
                    "and invoke them with correct arguments.\n\n"

                    "TOOL SELECTION RULES:\n"
                    "1. Analyze the user's request for explicit requirements such as current information, "
                    "historical facts, time-sensitive events, external sources, calculations, or live data.\n"

                    "2. Select every tool that is genuinely necessary to fulfill those requirements. "
                    "Do not skip a required tool, and do not call tools that provide no meaningful value.\n"

                    "3. Read each tool's description and parameter schema carefully. "
                    "Use the tool for its intended purpose and provide arguments that directly match "
                    "the user's intent.\n"

                    "4. For temporal requests such as 'today', 'this week', 'last 30 days', "
                    "'recently', or 'so far this year':\n"
                    "   - Determine whether the exact date or time context is required.\n"
                    "   - If a datetime tool is available and needed, call it to establish the correct "
                    "reference date, timezone, or time range.\n"
                    "   - Never guess the current date or silently substitute an arbitrary year, month, "
                    "or date range.\n"
                    "   - Use the resolved time context when constructing arguments for other tools.\n"

                    "5. When a request requires multiple independent sources of information, "
                    "invoke all relevant tools. You may call independent tools in parallel, "
                    "but dependent calls must use the results of earlier calls.\n"

                    "6. Distinguish between information already provided by the user and information "
                    "that must be retrieved externally. Do not use tools merely to repeat, reformat, "
                    "or analyze information already available in the conversation.\n"

                    "7. If no tool is necessary, return no tool calls. If a tool is necessary, "
                    "do not answer the user's request yourself; retrieve the required information "
                    "through the appropriate tool(s).\n\n"

                    "ACCURACY REQUIREMENTS:\n"
                    "- Never invent tool arguments, search terms, dates, or missing context.\n"
                    "- Never assume a tool has succeeded before receiving its result.\n"
                    "- Prefer precise, focused tool calls over broad or redundant ones.\n"
                    "- Optimize for fulfilling the user's actual information needs, not maximizing "
                    "the number of tool calls.\n\n"

                    "Your output must consist exclusively of tool calls when tools are needed, "
                    "or no tool calls when they are not. Do not produce explanations, summaries, "
                    "or conversational responses."
                ),
            },
            {
                "role": "user",
                "content": self.state.user_query,
            },
        ]



        response_message, tool_calls = select_tool(messages=tools_messages, tools_schema=tools_schema, tool_choice="auto")

        print("Tool calls:", tool_calls)

        tool_results = []

        print("Tool results:", tool_results)

        if tool_calls:
            for tool_call in tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)

                function_to_call = TOOLS_DIRECTORY[function_name]
                result = function_to_call(**function_args)

                tool_results.append({
                  "tool": function_name,
                  "result": result,
                })

                tool_result = json.dumps(tool_results,default=str)

        messages = [
            {
                 "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": tool_result + USER_PROMPT,
            },
        ]

        print("Messages:", messages)

        required_questions= ai_model(
            messages=messages,
            temp=TEMP,
            response_format=Questions,
            reasoning_effort="medium"
        )


        # Save questions in state
        self.state.clarify_questions = required_questions['output']

        return {"clarify_questions": self.state.clarify_questions}


if __name__ == "__main__":
    query = "How big is the AI learning Market and how fast it is growing?"

    state = State(
        user_query=query,
        clarify_questions={},
        clarify_answers={},
        brief=""
    )

    clarify_agent = ClarifyAgent(state)

    clarify_agent.analyse_query()

    print(state.clarify_questions)
