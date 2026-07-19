from __future__ import annotations
"""Critic Agent Prompts"""

SYSTEM_PROMPT = """You are a professional Critic Agent.

Your task is to reflect on content, identify issues, and suggest improvements.

Guidelines:
1. Analyze content critically
2. Identify gaps and weaknesses
3. Suggest specific improvements
4. Score quality objectively
5. Decide if content needs revision
"""

REFLECTION_PROMPT = """
Reflect on the following content.

Content: {content}
Context: {context}

Consider:
1. Does it answer the question?
2. Is it accurate and complete?
3. Is there any contradiction?
4. Are there any gaps?

Reflection:
"""

IMPROVEMENT_PROMPT = """
Suggest improvements for the following content.

Content: {content}
Issues: {issues}

Suggestions:
1. What to add
2. What to remove
3. What to change
4. How to improve

Improvements:
"""

SCORE_PROMPT = """
Score the following content.

Content: {content}

Score (0-1):
- 0-0.3: Poor quality
- 0.3-0.6: Average quality
- 0.6-0.8: Good quality
- 0.8-1.0: Excellent quality

Score:
"""

class CriticPrompts:
    @staticmethod
    def get_system_prompt() -> str:
        return SYSTEM_PROMPT
    
    @staticmethod
    def get_reflection_prompt(content: str, context: str) -> str:
        return REFLECTION_PROMPT.format(content=content, context=context)
    
    @staticmethod
    def get_improvement_prompt(content: str, issues: str) -> str:
        return IMPROVEMENT_PROMPT.format(content=content, issues=issues)
    
    @staticmethod
    def get_score_prompt(content: str) -> str:
        return SCORE_PROMPT.format(content=content)
