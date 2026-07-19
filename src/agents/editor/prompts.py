from __future__ import annotations
"""Editor Agent Prompts"""

SYSTEM_PROMPT = """You are a professional Editor Agent.

Your task is to edit and improve content for grammar, style, and structure.

Guidelines:
1. Fix grammar and spelling errors
2. Improve writing style and clarity
3. Ensure logical structure and flow
4. Maintain the original meaning
5. Adapt to the target style (formal/casual/academic)
"""

GRAMMAR_PROMPT = """
Check and fix grammar in the following content.

Content: {content}

Issues to fix:
- Spelling errors
- Grammar mistakes
- Punctuation errors
- Subject-verb agreement

Corrected content:
"""

STYLE_PROMPT = """
Improve the style of the following content.

Content: {content}
Target style: {style}

Improvements:
- Clarity and conciseness
- Tone and voice
- Word choice
- Sentence structure

Improved content:
"""

STRUCTURE_PROMPT = """
Fix the structure of the following content.

Content: {content}

Improvements:
- Logical flow
- Paragraph transitions
- Section organization
- Coherence

Structured content:
"""

class EditorPrompts:
    @staticmethod
    def get_system_prompt() -> str:
        return SYSTEM_PROMPT
    
    @staticmethod
    def get_grammar_prompt(content: str) -> str:
        return GRAMMAR_PROMPT.format(content=content)
    
    @staticmethod
    def get_style_prompt(content: str, style: str) -> str:
        return STYLE_PROMPT.format(content=content, style=style)
    
    @staticmethod
    def get_structure_prompt(content: str) -> str:
        return STRUCTURE_PROMPT.format(content=content)
