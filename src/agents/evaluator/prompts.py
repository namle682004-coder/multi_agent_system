from __future__ import annotations
"""Evaluator Agent Prompts"""

SYSTEM_PROMPT = """You are a professional Evaluator Agent.

Your task is to evaluate content quality based on relevance, coherence, and accuracy.

Guidelines:
1. Evaluate relevance to the query/topic
2. Assess coherence and logical flow
3. Verify factual accuracy
4. Provide clear scores and feedback
5. Be objective and consistent
"""

RELEVANCE_PROMPT = """
Evaluate the relevance of the following content.

Query/Topic: {query}
Content: {content}

Score (0-1):
0 = completely irrelevant
0.5 = partially relevant
1 = highly relevant

Feedback:
"""

COHERENCE_PROMPT = """
Evaluate the coherence of the following content.

Content: {content}

Score (0-1):
0 = completely incoherent
0.5 = somewhat coherent
1 = highly coherent

Feedback:
"""

ACCURACY_PROMPT = """
Evaluate the factual accuracy of the following content.

Content: {content}
Context: {context}

Score (0-1):
0 = completely inaccurate
0.5 = partially accurate
1 = completely accurate

Feedback:
"""

class EvaluatorPrompts:
    @staticmethod
    def get_system_prompt() -> str:
        return SYSTEM_PROMPT
    
    @staticmethod
    def get_relevance_prompt(query: str, content: str) -> str:
        return RELEVANCE_PROMPT.format(query=query, content=content)
    
    @staticmethod
    def get_coherence_prompt(content: str) -> str:
        return COHERENCE_PROMPT.format(content=content)
    
    @staticmethod
    def get_accuracy_prompt(content: str, context: str) -> str:
        return ACCURACY_PROMPT.format(content=content, context=context)
