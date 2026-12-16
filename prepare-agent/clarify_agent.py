from memory.state import State


class ClarifyAgent(State):

    def analyse_query(self):
        #Thinking - Analyse query and return requied info need to do research
        prompt = f""""
        Analyse this query what are the reuired infos
        {State.clarify.combine_query}
        """

        #save info in state

        return {'required_info': prompt}

    def combine_query(self):
        #Get user query
        user_query = State.clarify.combine_query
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
        prompt = f"""
        Find missing data and create questions
        {State.clarify.combine_query} and {State.clarify.info}
        """

        return {'questions': prompt}
