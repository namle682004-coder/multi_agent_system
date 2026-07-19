from __future__ import annotations
"""Citation Tool - Format and manage citations"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import re
from loguru import logger


class CitationTool:
    """Tool for citation operations"""
    
    def __init__(self):
        self.styles = {
            "apa": self._format_apa,
            "mla": self._format_mla,
            "chicago": self._format_chicago,
            "ieee": self._format_ieee,
            "harvard": self._format_harvard,
            "vancouver": self._format_vancouver,
        }
    
    async def format(self, source: Dict[str, Any], style: str = "apa") -> str:
        """Format a citation"""
        formatter = self.styles.get(style, self._format_apa)
        return formatter(source)
    
    async def format_batch(
        self,
        sources: List[Dict[str, Any]],
        style: str = "apa",
    ) -> List[str]:
        """Format multiple citations"""
        return [await self.format(s, style) for s in sources]
    
    async def extract_from_text(self, text: str) -> List[Dict[str, Any]]:
        """Extract citations from text"""
        citations = []
        
        # Pattern: (Author, Year)
        pattern = r"\(([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?),\s*(\d{4})\)"
        matches = re.findall(pattern, text)
        
        for match in matches:
            citations.append({
                "author": match[0],
                "year": int(match[1]),
                "text": f"({match[0]}, {match[1]})",
                "source": "extracted",
            })
        
        return citations
    
    async def generate_bibliography(
        self,
        sources: List[Dict[str, Any]],
        style: str = "apa",
    ) -> str:
        """Generate bibliography"""
        formatted = await self.format_batch(sources, style)
        
        if style == "apa":
            title = "References"
        elif style == "mla":
            title = "Works Cited"
        else:
            title = "Bibliography"
        
        result = f"## {title}\n\n"
        for citation in formatted:
            result += f"- {citation}\n"
        
        return result
    
    def get_styles(self) -> List[str]:
        """Get supported styles"""
        return list(self.styles.keys())
    
    def _format_apa(self, source: Dict[str, Any]) -> str:
        author = source.get("author", "Unknown")
        year = source.get("year", "n.d.")
        title = source.get("title", "Untitled")
        source_name = source.get("source", "")
        url = source.get("url", "")
        doi = source.get("doi", "")
        
        result = f"{author} ({year}). {title}"
        if source_name:
            result += f". {source_name}"
        if doi:
            result += f". https://doi.org/{doi}"
        elif url:
            result += f". Retrieved from {url}"
        return result
    
    def _format_mla(self, source: Dict[str, Any]) -> str:
        author = source.get("author", "Unknown")
        title = source.get("title", "Untitled")
        source_name = source.get("source", "")
        year = source.get("year", "")
        url = source.get("url", "")
        
        result = f"{author}. \"{title}\""
        if source_name:
            result += f" {source_name}"
        if year:
            result += f", {year}"
        if url:
            result += f". Web. {url}"
        return result
    
    def _format_chicago(self, source: Dict[str, Any]) -> str:
        author = source.get("author", "Unknown")
        title = source.get("title", "Untitled")
        source_name = source.get("source", "")
        year = source.get("year", "")
        publisher = source.get("publisher", "")
        url = source.get("url", "")
        
        result = f"{author}. \"{title}\""
        if source_name:
            result += f" {source_name}"
        if publisher:
            result += f" ({publisher}"
        if year:
            result += f", {year})"
        if url:
            result += f". {url}"
        return result
    
    def _format_ieee(self, source: Dict[str, Any]) -> str:
        author = source.get("author", "Unknown")
        title = source.get("title", "Untitled")
        source_name = source.get("source", "")
        year = source.get("year", "")
        doi = source.get("doi", "")
        url = source.get("url", "")
        
        result = f"{author}, \"{title}\""
        if source_name:
            result += f", {source_name}"
        if year:
            result += f", {year}"
        if doi:
            result += f", doi: {doi}"
        elif url:
            result += f", [Online]. Available: {url}"
        return result
    
    def _format_harvard(self, source: Dict[str, Any]) -> str:
        author = source.get("author", "Unknown")
        year = source.get("year", "")
        title = source.get("title", "Untitled")
        source_name = source.get("source", "")
        url = source.get("url", "")
        
        result = f"{author} ({year}). {title}"
        if source_name:
            result += f". {source_name}"
        if url:
            result += f". Available at: {url}"
        result += f" [Accessed {datetime.utcnow().strftime('%d %B %Y')}]"
        return result
    
    def _format_vancouver(self, source: Dict[str, Any]) -> str:
        author = source.get("author", "Unknown")
        title = source.get("title", "Untitled")
        source_name = source.get("source", "")
        year = source.get("year", "")
        doi = source.get("doi", "")
        url = source.get("url", "")
        
        result = f"{author}. {title}"
        if source_name:
            result += f". {source_name}"
        if year:
            result += f"; {year}"
        if doi:
            result += f". doi: {doi}"
        elif url:
            result += f". Available from: {url}"
        return result