import json

from memory.state import State
from utils.ai_models import ai_model


class ClarifyAgent(State):

    def analyse_query(self):
        #Thinking - Analyse query and return requied info need to do research
        SYSTEM_PROMPT = """You are a researcher who have 30 years of research experience.
        You task is to analyse the given topic deeply and come-up with the extenal information required or data need to do that research.
        """

        USER_PROMPT = f""""
        Analyse this query what are the reuired infos
        {self.clarify.combine_query}
        """

        TEMP = 0.0

        required_info = ai_model(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=USER_PROMPT,
            temp=TEMP)

        #save info in state
        self.clarify.info = required_info

        return {'required_info': required_info}

    def combine_query(self):
        #Get user query
        user_query = self.clarify.combine_query
        #Put user_query into combine query too when saving to state
        #combine_query + answer = combine_query
        #soo on for next too
        #Save combine_query in the state

        return user_query


    def question_user(self):
        #Compare the user_query get and required_info from state
        # and return questions (if requiredment is not fullfiled)
        # if reuqirement is done exit it.
        # Save combine_query in DB.

        SYSTEM_PROMPT = """
        Analyze the query and required info. If information is missing, return a JSON object
        mapping question keys to questions, e.g. {"q1": "What is your budget?", "q2": "Which platform?"}.
        If no information is missing, return {}.
        """

        USER_PROMPT = f"""
        Find missing data and create questions:
        Query: {self.clarify.combine_query}
        Required Info: {self.clarify.info}
        """


        TEMP=0.0

        raw_response = ai_model(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=USER_PROMPT,
            temp=TEMP
        )

        questions = json.loads(raw_response)

        #save in state
        self.clarify.questions = questions

        return {'questions': questions}
