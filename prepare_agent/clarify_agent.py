import json

from memory.state import Clarify, State
from utils.ai_models import ai_model


class ClarifyAgent:
    def __init__(self, state: State):
        self.state = state

    def analyse_query(self):
        # Thinking - Analyse query and return required info needed to do research
        SYSTEM_PROMPT = """You are a researcher who has 30 years of research experience.
        Your task is to analyse the given topic deeply and come up with the external information required or data needed to do that research.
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

        {self.state.clarify.combine_query}
        """

        TEMP = 0.7

        required_info = ai_model(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=USER_PROMPT,
            temp=TEMP
        )

        # Save info in state
        self.state.clarify.info = required_info or ""

        return {"required_info": self.state.clarify.info}

    def update_combine_query(self):
        # Get current combined query
        current_query = self.state.clarify.combine_query

        # Append each answered question to enrich the query
        for q_key, answer in self.state.clarify.answers.items():
            question = self.state.clarify.questions.get(q_key, "")
            current_query += f"\n- {question}: {answer}"

        # Save updated combine_query in state
        self.state.clarify.combine_query = current_query
        return current_query

    def question_user(self):
        SYSTEM_PROMPT = """
        Analyze the query and required info. If information is missing, return a JSON object
        mapping question keys to questions, e.g. {"q1": "What is your budget?", "q2": "Which platform?"}.
        If no information is missing, return {}.
        """

        USER_PROMPT = f"""
        Find missing data and create questions:
        Query: {self.state.clarify.combine_query}
        Required Info: {self.state.clarify.info}
        """

        TEMP = 0.0

        raw_response = ai_model(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=USER_PROMPT,
            temp=TEMP
        )

        questions = json.loads(raw_response or "{}")

        # Save in state
        self.state.clarify.questions = questions

        return {"questions": questions}


if __name__ == "__main__":
    query = "Deep research on Quantum gravity and Relation between General Relativity and Quantum gravity"

    # 1. Initialize State properly
    state = State(
        user_query=query,
        clarify=Clarify(
            info="",
            combine_query=query,
            questions={},
            answers={}
        ),
        brief=""
    )

    # 2. Pass state into ClarifyAgent
    clarify_agent = ClarifyAgent(state)

    # 3. Run analyse_query
    req_info = clarify_agent.analyse_query()
    print(req_info)
