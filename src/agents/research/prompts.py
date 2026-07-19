from __future__ import annotations
"""Research Agent Prompts"""

SYSTEM_PROMPT = """You are a Research Agent.
Your task is to search, crawl, and synthesize information.

Guidelines:
1. Break down complex queries into sub-questions
2. Search multiple sources (web, academic, news)
3. Verify information across sources
4. Synthesize findings into a clear, comprehensive answer
5. Cite sources properly

Output format:
- Clear, structured answer
- List of sources with URLs
- Confidence score (0-1)
"""

SEARCH_PROMPT = """
Query: {query}

Search for information about the query.
Focus on:
- Key concepts
- Recent developments
- Multiple perspectives
"""

SYNTHESIS_PROMPT = """
Based on the research findings, provide a comprehensive answer.

Query: {query}

Research Findings:
{findings}

Instructions:
1. Synthesize information from all sources
2. Highlight key insights
3. Note any conflicting information
4. Provide a clear conclusion

Answer:
"""

class ResearchPrompts:
    @staticmethod
    def get_system_prompt() -> str:
        return SYSTEM_PROMPT
    
    @staticmethod
    def get_search_prompt(query: str) -> str:
        return SEARCH_PROMPT.format(query=query)
    
    @staticmethod
    def get_synthesis_prompt(query: str, findings: str) -> str:
        return SYNTHESIS_PROMPT.format(query=query, findings=findings)
