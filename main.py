
import json

from memory.state import State
from prepare_agent.brief_agent import BriefAgent
from prepare_agent.clarify_agent import ClarifyAgent


#Ask questions one by one to user
def ask_clarification(clarify_questions) -> dict:

    answers = {}

    # Parse JSON if the agent returned a string
    if isinstance(clarify_questions, str):
        try:
            clarify_questions = json.loads(clarify_questions)
        except json.JSONDecodeError as e:
            print(f"Error parsing clarification questions: {e}")
            return answers

    # Support both possible response formats
    questions = clarify_questions.get(
        "clarifying_questions",
        clarify_questions.get("questions", [])
    )

    if not questions:
        print("\nNo clarification questions found.")
        return answers

    print("\nResearch Clarification")
    print(f"Found {len(questions)} questions.")

    for i, q in enumerate(questions, start=1):

        question_id = q.get("id", i)
        question = q.get("question", "")
        options = q.get("options", [])

        print("\n" + "=" * 60)
        print(f"Question {i}/{len(questions)}")
        print("=" * 60)

        print(f"\n{question}\n")

        # If options are available
        if options:

            for j, option in enumerate(options, start=1):
                print(f"{j}. {option}")

            while True:
                choice = input(
                    "\nSelect an option (number): "
                ).strip()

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

        # If no options, accept free-text answer
        else:
            while True:
                answer = input("Your answer: ").strip()

                if answer:
                    break

                print("Answer cannot be empty.")

        answers[question_id] = answer

        print(f"\nAnswer saved: {answer}")

    print("\n" + "=" * 60)
    print("Clarification completed.")
    print("=" * 60)

    return answers


def start_research(user_query: str):

    if not user_query:
        print("Research query cannot be empty.")
        return

    state = State(
        user_query=user_query,
        clarify_questions={},
        clarify_answers={},
        brief=""
    )

    # Generate clarification questions
    clarify_agent = ClarifyAgent(state=state)

    clarify_agent.analyse_query()

    print("\nGenerated Clarification Questions:")
    print(state.clarify_questions)

    # Ask questions interactively
    state.clarify_answers = ask_clarification(
        state.clarify_questions
    )

    # Display final answers
    print("\nFinal Clarification Answers:")

    print(json.dumps(
        state.clarify_answers,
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
