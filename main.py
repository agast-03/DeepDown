import json

from agent_state.state import State
from prepare_agent.brief_agent import BriefAgent
from prepare_agent.clarify_agent import ClarifyAgent

MAX_CLARIFY_LOOPS = 5


def _is_other_option(answer: str) -> bool:
    normalized = answer.strip().lower()
    return normalized.startswith("other")


def ask_clarification(clarify_question, loop_number: int) -> str:
    # Parse JSON if the agent returned a string
    if isinstance(clarify_question, str):
        try:
            clarify_question = json.loads(clarify_question)
        except json.JSONDecodeError as e:
            print(f"Error parsing clarification question: {e}")
            return ""

    if not isinstance(clarify_question, dict):
        print("\nNo clarification question found.")
        return ""

    # Support a single question, and older list-based formats
    if "question" in clarify_question:
        question_item = clarify_question
    else:
        questions = clarify_question.get(
            "clarifying_questions",
            clarify_question.get("questions", []),
        )
        question_item = questions[0] if questions else {}

    question = question_item.get("question", "")
    options = question_item.get("options", [])

    if not question:
        print("\nNo clarification question found.")
        return ""

    print("\n" + "=" * 60)
    print(f"Question {loop_number}/{MAX_CLARIFY_LOOPS}")
    print("=" * 60)
    print(f"\n{question}\n")

    if options:
        for j, option in enumerate(options, start=1):
            print(f"{j}. {option}")

        while True:
            choice = input("\nSelect an option (number): ").strip()

            try:
                choice = int(choice)

                if 1 <= choice <= len(options):
                    answer = options[choice - 1]
                    break

                print(
                    f"Please enter a number between "
                    f"1 and {len(options)}."
                )

            except ValueError:
                print("Invalid input. Please enter a number.")
    else:
        while True:
            answer = input("Your answer: ").strip()

            if answer:
                break

            print("Answer cannot be empty.")

    if _is_other_option(answer):
        while True:
            custom_answer = input("Please specify: ").strip()
            if custom_answer:
                answer = custom_answer
                break
            print("Answer cannot be empty.")

    print(f"\nAnswer saved: {answer}")
    print("\n" + "=" * 60)
    print("Clarification saved.")
    print("=" * 60)

    return answer


def start_research(user_query: str):

    if not user_query:
        print("Research query cannot be empty.")
        return

    state = State(user_query=user_query)

    for i in range(MAX_CLARIFY_LOOPS):
        loop_number = i + 1
        clarify_agent = ClarifyAgent(state=state)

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
    print(json.dumps(
        state.clarify_history,
        indent=4,
        ensure_ascii=False
    ))

    brief_agent = BriefAgent(state=state)

    brief_agent.generate_brief()

    print(state.brief)

    return state


if __name__ == "__main__":

    user_query = input(
        "\nResearch Anything Deeply >> "
    ).strip()

    state = start_research(user_query)
