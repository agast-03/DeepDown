from memory.db import create_session, init_db

init_db()


user_query = input("Research Anything Deeply >> ").strip()

def start_research(user_query: str):
    if user_query:
        session_id = create_session(user_query)
        print(f"Started research session #{session_id}")

start_research(user_query=user_query)
