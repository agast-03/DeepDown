
from memory.state import State
from utils.ai_models import ai_model


class ClarifyAgent:
    def __init__(self, state: State):
        self.state = state

    def analyse_query(self):
        # Thinking - Analyse query and return required info needed to do research
        SYSTEM_PROMPT = """You are a researcher who has 30 years of research experience.
        Your task is to analyse the given topic deeply and come up with questions need to aks user to get more clarification on there research topic.
        """

        USER_PROMPT = f"""
        Analyse this query and list what are the required infos. Make sure to give
        output in JSON format, not in any other format, and with no unnecessary text:

        Remember that you are asking question back to human we want to research on topic
        That means questions should only to clarify what exactly they want to research on
        To clarify youself.

        Questions should be asked arond the topic only.

        Example:
            User_Query: "Do a Deep research on how fast AI is growing"
            You: Ok User want to research on AI growth so I need to ask for
            in which year they want to see the growth of AI.
            Ask user: "In which year you want to see AI growth?"
            Options: Give 4 option to choose

        Note: Don't aks question more than five: Question Limit is: 0 to 5
        Note: It is not nessary to ask all 5 questions according to user topic
        pick number of question.

        Warning for you: I don't want this '\n' I want pure json format.

        {self.state.user_query}
        """

        TEMP = 0.7

        required_questions = ai_model(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=USER_PROMPT,
            temp=TEMP
        )

        # Save questions in state
        self.state.clarify_questions = required_questions or ""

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

# TODO: Add C-O-T to it so it can ask a better and deep question
# Also Add Structured output
