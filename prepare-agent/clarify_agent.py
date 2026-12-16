#Takes user query
# Process it internally - Think
# Comeup with what more user query is needed for research
# Ask a user query for that data
# wait for user response
# Process it internally - Think
# Save to DB
# Move on to next step.


class ClarifyAgent:
    def __init__(self, user_query:str):
        self.user_query = user_query

    def analyse_query(self):
        #Thinking - Analyse query and return requied info need to do research
        prompt = f""""
        Analyse this query what are the reuired infos
        {self.user_query}
        """

        #save info in state

        return {'required_info': prompt}

    def combine_query(self):
        #Get user query
        #Combine previous user query + current user query
        #Save in the state
        pass


    def question_user(self, info):
        #Compare the user_query get and required_info from state
        # and return questions (if requiredment is not fullfiled)
        # if reuqirement is done exit it.
        # Save user_query in DB.
        prompt = f"""
        Find missing data and create questions
        {self.user_query} and {info}
        """

        return {'questions': prompt}
