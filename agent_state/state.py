from pydantic import BaseModel, Field


class State(BaseModel):
    user_query: str
    clarify_questions: dict = Field(default_factory=dict)
    clarify_answers: dict = Field(default_factory=dict)
    clarify_history: list[dict] = Field(default_factory=list)
    brief: str = ""
