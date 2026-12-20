from pydantic import BaseModel


class State(BaseModel):
    user_query: str
    clarify_info: dict
    brief: str
