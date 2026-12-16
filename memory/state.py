from pydantic import BaseModel


class Calrify(BaseModel):
    info:str
    combine_query: str
    questions: dict
    answers: dict


class State(BaseModel):
    user_query: str
    clarify: Calrify
    brief: str
