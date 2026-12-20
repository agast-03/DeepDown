from memory.db import create_session, init_db
from memory.state import State
from prepare_agent.clarify_agent import ClarifyAgent

init_db()


user_query = input("Research Anything Deeply >> ").strip()

def start_research(user_query: str):
    if user_query:
        session_id = create_session(user_query)
        print(f"Started research session #{session_id}")

start_research(user_query=user_query)

if __name__ == "__main__":

    state = State(
        user_query=user_query,
        clarify_questions={},
        clarify_answers={},
        brief=""
    )
    clarify_agent = ClarifyAgent(state=state)

    clarify_agent.analyse_query()

    print(state.clarify_questions)
