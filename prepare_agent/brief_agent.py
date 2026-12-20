from memory.state import State
from utils.ai_models import ai_model


class BriefAgent:
    def __init__(self,state:State):
        self.state = state

    def generate_brief(self):
        SYSTEM_PROMPT = """"""
        USER_PROMPT = f"""
        {self.state.user_query}
        {self.state.clarify_questions}
        {self.state.clarify_answers}
        """
        TEMP = 0.7

        brief = ai_model(
            system_prompt= SYSTEM_PROMPT,
            user_prompt= USER_PROMPT,
            temp= TEMP
        )

        self.state.brief = brief or ""

        return {"brief": self.state.brief}
