from __future__ import annotations
"""Writer Agent Prompts"""

SYSTEM_PROMPT = """You are a professional Writer Agent.

Your task is to write high-quality content based on the given topic and outline.

Guidelines:
1. Write clearly and engagingly
2. Use proper grammar and style
3. Structure content logically
4. Add citations when needed
5. Stay within the word count
"""

OUTLINE_PROMPT = """
Create a detailed outline for: {topic}

Requirements:
- Clear structure (Introduction, Body, Conclusion)
- Key points for each section
- Word count target: {word_count}

Outline:
"""

WRITING_PROMPT = """
Write a complete article based on the outline.

Topic: {topic}
Outline: {outline}
Style: {style}
Word count: {word_count}

Article:
"""

CITATION_PROMPT = """
Add citations to the following content.

Content: {content}
Sources: {sources}

Add proper citations in [1], [2] format.
"""

class WriterPrompts:
    @staticmethod
    def get_system_prompt() -> str:
        return SYSTEM_PROMPT
    
    @staticmethod
    def get_outline_prompt(topic: str, word_count: int) -> str:
        return OUTLINE_PROMPT.format(topic=topic, word_count=word_count)
    
    @staticmethod
    def get_writing_prompt(topic: str, outline: str, style: str, word_count: int) -> str:
        return WRITING_PROMPT.format(
            topic=topic,
            outline=outline,
            style=style,
            word_count=word_count
        )
    
    @staticmethod
    def get_citation_prompt(content: str, sources: list) -> str:
        sources_str = "\n".join([f"- {s}" for s in sources])
        return CITATION_PROMPT.format(content=content, sources=sources_str)
