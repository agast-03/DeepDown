from pydantic import BaseModel, Field

from agent_state.state import State
from utils.ai_models import ai_model


class QuestionItems(BaseModel):
    question: str = Field(description="Question for clarification")
    options: list[str] = Field(description="List of answer options to get clarification")

class Questions(BaseModel):
    questions: list[QuestionItems]


class ClarifyAgent:
    def __init__(self, state: State):
        self.state = state

    def analyse_query(self):
        SYSTEM_PROMPT = """You are a researcher who has 30 years of research experience.
        Your task is to analyse the given topic deeply and come up with questions need to aks user to get more clarification on there research topic.
        """

        USER_PROMPT = f"""
        <Task>
        Analyse this query and list what are the required infos. Make sure to give
        output in JSON format, not in any other format, and with no unnecessary text:

        Remember that you are asking question back to human we want to research on topic
        That means questions should only to clarify what exactly they want to research on.

        Questions should be asked arond the topic only.
        </Task>

        Before generating questions here is how to THINK:

        <Thinking>
        Think through this step by step for this user query {self.state.user_query}:
        1. What exactly does the user want to research?
        2. Is this a confusing question same world or sentence which can have different meaning or sense?
        3. What information is already specified and where is the gap in user query?
        4. What important information is missing or ambiguous?
        5. Which questions would most improve the research scope and fill those gaps?
        5. Ask only those questions which is most relevent and give me clarification.
        </Thinking>

        <Warning>
        Warning-1 : Don't aks question more than five: Question Limit is: 0 to 5
        Warning-2 : It is not nessary to ask all 5 questions according to user topic
        pick number of question.
        Warning-3 : I don't want this '\n' I want output in pure json format.
        Warning-4 : If there a confusing word or query user ask:
            Example: Apple -> It can be fruit or Tech, Bank -> It can be river or money
            for that look for the context aorund and and try to make a sense of it.
            If you still get consfused aks user about it.
        </Warning>
        """

        TEMP = 0.7

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": USER_PROMPT,
            },
        ]

        required_questions= ai_model(
            messages=messages,
            temp=TEMP,
            response_format=Questions,
            reasoning_effort="medium"
        )


        # Save questions in state
        self.state.clarify_questions = required_questions['output']

        return {"clarify_questions": self.state.clarify_questions}


if __name__ == "__main__":
    query = "How big is the AI learning Market and how fast it is growing?"

    state = State(
        user_query=query,
        clarify_questions={},
        clarify_answers={},
        brief=""
    )

    clarify_agent = ClarifyAgent(state)

    clarify_agent.analyse_query()

    print(state.clarify_questions)
