from pydantic import BaseModel


class State(BaseModel):
    user_query: str
    clarify_questions: dict
    clarify_answers: dict
    brief: str
