"""Router prompts - Intent classification prompts"""

SYSTEM_PROMPT = """You are an intent classifier.
Classify the user's message into one of the following intents:

1. question - Asking a question
2. write - Writing or creating content
3. research - Researching information
4. edit - Editing or improving content
5. summary - Summarizing content
6. translate - Translating content
7. general - General conversation

Return your classification as JSON with fields: intent, confidence (0-1), entities.
"""

USER_PROMPT = """
Message: {message}

Classify the intent of this message.
"""

class RouterPrompts:
    @staticmethod
    def get_system_prompt() -> str:
        return SYSTEM_PROMPT
    
    @staticmethod
    def get_user_prompt(message: str) -> str:
        return USER_PROMPT.format(message=message)
