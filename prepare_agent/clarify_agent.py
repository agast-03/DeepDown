import json
import sys
from pathlib import Path

if __name__ == "__main__":
    _project_root = Path(__file__).resolve().parents[1]
    if str(_project_root) not in sys.path:
        sys.path.insert(0, str(_project_root))

from pydantic import BaseModel, Field

from agent_state.state import State
from utils.ai_models import ai_model
from utils.ai_models import select_tool
from tools_mcp.tools_directory import TOOLS_DIRECTORY
from tools_mcp.tools_schema import tools_schema


class Question(BaseModel):
    question: str = Field(description="One clarification question for the user")
    options: list[str] = Field(description="List of answer options for this question")


class ClarifyAgent:
    def __init__(self, state: State):
        self.state = state

    def _answered_history(self) -> list[dict]:
        return [
            item for item in self.state.clarify_history
            if str(item.get("answer", "")).strip()
        ]

    def _build_context(self) -> str:
        lines = [f"Original user query: {self.state.user_query}"]
        history = self._answered_history()

        if not history:
            lines.append("No clarification answers yet.")
            return "\n".join(lines)

        lines.append("Clarification so far:")
        for item in history:
            lines.append(f"{item.get('loop')}. Q: {item.get('question', '')}")
            lines.append(f"   A: {item.get('answer', '')}")

        return "\n".join(lines)

    def analyse_query(self):
        context = self._build_context()
        previous_questions = [
            item.get("question", "")
            for item in self.state.clarify_history
            if item.get("question")
        ]

        SYSTEM_PROMPT = """You are a researcher who has 30 years of research experience.
        Your task is to analyse the given topic deeply and come up with one question to ask the user
        to get more clarification on their research topic.
        """

        USER_PROMPT = f"""
        <Task>
        Analyse the original query plus every clarification answer given so far.
        Use the tool result to understand the topic, then ask the next most useful question.

        Remember that you are asking a question back to a human who wants to research this topic.
        The question should only clarify what exactly they want to research.

        Use the tool result to understand the topic and identify what information
        is already available.

        Do not ask questions that the original query, previous answers, or tool result already answer.

        If the tool result is relevant, use it to make the clarification question
        more specific and useful.

        If the tool result is empty, irrelevant, outdated, or conflicting, identify
        the information gap and ask only a question that helps resolve it.

        Do not treat search snippets as verified facts.

        Never repeat a question that was already asked.
        Previously asked questions: {previous_questions or "None"}
        </Task>

        Current research context:
        {context}

        <Thinking>
        Think through this step by step:
        1. What exactly does the user want to research, given the original query and answers so far?
        2. Is this a confusing question, word, or sentence which can have different meanings?
        3. What information is already specified, and where is the remaining gap?
        4. What important information is still missing or ambiguous?
        5. Which single new question would most improve the research scope?
        </Thinking>

        <Warning>
        Warning-1: Ask exactly one new question.
        Warning-2: Ask a question that follows from the original topic and previous answers.
        Warning-3: Do not repeat any previously asked question.
        Warning-4: Return pure JSON that matches the required schema.
        Warning-5: If there is a confusing word or query:
            Example: Apple -> It can be fruit or Tech, Bank -> It can be river or money
            look at the surrounding context and try to make sense of it.
            If you are still confused, ask the user about it.
        </Warning>
        """

        TEMP = 0.7

        tools_messages = [
            {
                "role": "system",
                "content": (
                    "You are a precise tool-selection agent. Your sole responsibility is "
                    "to determine whether one available tool is necessary for this clarification round "
                    "and, if so, invoke that single tool with correct arguments.\n\n"

                    "TOOL SELECTION RULES:\n"
                    "1. Analyze the current research context, including the original query and any "
                    "clarification answers already given.\n"

                    "2. Call at most one tool this round. Choose the single tool that will most help "
                    "ask the next clarification question. If no tool is needed, return no tool calls.\n"

                    "3. Read each tool's description and parameter schema carefully. "
                    "Use the tool for its intended purpose and provide arguments that match "
                    "the current research context, not only the original query.\n"

                    "4. For temporal requests such as 'today', 'this week', 'last 30 days', "
                    "'recently', or 'so far this year':\n"
                    "   - Determine whether the exact date or time context is required.\n"
                    "   - If a datetime tool is available and needed, call it to establish the correct "
                    "reference date, timezone, or time range.\n"
                    "   - Never guess the current date or silently substitute an arbitrary year, month, "
                    "or date range.\n"

                    "5. Do not call tools in parallel. Do not call more than one tool in this round.\n"

                    "6. Distinguish between information already provided by the user and information "
                    "that must be retrieved externally. Do not use tools merely to repeat, reformat, "
                    "or analyze information already available in the conversation.\n"

                    "7. If a tool is necessary, do not answer the user's request yourself; retrieve "
                    "the required information through that one tool.\n\n"

                    "ACCURACY REQUIREMENTS:\n"
                    "- Never invent tool arguments, search terms, dates, or missing context.\n"
                    "- Never assume a tool has succeeded before receiving its result.\n"
                    "- Prefer a precise, focused tool call over a broad or redundant one.\n"
                    "- Do not repeat a search that previous rounds already used unless the new "
                    "answers change what needs to be looked up.\n\n"

                    "Your output must consist exclusively of at most one tool call when a tool is needed, "
                    "or no tool calls when none is needed. Do not produce explanations, summaries, "
                    "or conversational responses."
                ),
            },
            {
                "role": "user",
                "content": context,
            },
        ]

        response_message, tool_calls = select_tool(
            messages=tools_messages,
            tools_schema=tools_schema,
            tool_choice="auto",
        )

        print("Tool calls:", tool_calls)

        tool_result = ""

        if tool_calls:
            tool_call = tool_calls[0]
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            function_to_call = TOOLS_DIRECTORY[function_name]
            result = function_to_call(**function_args)

            tool_result = json.dumps(
                {"tool": function_name, "result": result},
                default=str,
            )

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": (
                    f"Tool result for this round:\n{tool_result or 'No tool was used.'}\n\n"
                    + USER_PROMPT
                ),
            },
        ]

        print("Messages:", messages)

        required_question = ai_model(
            messages=messages,
            temp=TEMP,
            response_format=Question,
            reasoning_effort="medium",
        )

        question_output = required_question["output"]
        loop_number = len(self.state.clarify_history) + 1

        self.state.clarify_history.append({
            "loop": loop_number,
            "question": question_output["question"],
            "options": question_output["options"],
            "answer": "",
        })
        self.state.clarify_questions[str(loop_number)] = question_output

        return {"clarify_question": question_output}


if __name__ == "__main__":
    from main import MAX_CLARIFY_LOOPS, ask_clarification

    user_query = input("\nResearch Anything Deeply >> ").strip()
    if not user_query:
        print("Research query cannot be empty.")
        raise SystemExit(1)

    state = State(user_query=user_query)
    clarify_agent = ClarifyAgent(state=state)

    for i in range(MAX_CLARIFY_LOOPS):
        loop_number = i + 1

        clarify_agent.analyse_query()

        current_question = state.clarify_questions.get(str(loop_number), {})
        answer = ask_clarification(current_question, loop_number)

        if state.clarify_history:
            state.clarify_history[-1]["answer"] = answer

        state.clarify_answers[str(loop_number)] = {
            "question": current_question.get("question", ""),
            "answer": answer,
        }

    print("\nFinal Clarification History:")
    print(json.dumps(state.clarify_history, indent=4, ensure_ascii=False))
