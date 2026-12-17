from pydantic import BaseModel


class Clarify(BaseModel):
    info:str
    combine_query: str
    questions: dict
    answers: dict


class State(BaseModel):
    user_query: str
    clarify: Clarify
    brief: str
