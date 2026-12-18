from memory.state import State
from utils.ai_models import ai_model


class BriefAgent(State):
    SYSTEM_PROMPT = """"""
    USER_PROMPT = """"""
    TEMP = 0.0

    def generate_brief(self):
        brief = ai_model(
            system_prompt= self.SYSTEM_PROMPT,
            user_prompt=self.USER_PROMPT,
            temp=self.TEMP
        )

        self.brief = brief

        return {"brief":brief}
