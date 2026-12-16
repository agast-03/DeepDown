from pydantic import BaseModel


class Calrify(BaseModel):
    info:str
    query: str


class State(BaseModel):
    user_query: str
    clarify: Calrify
    brief: str
