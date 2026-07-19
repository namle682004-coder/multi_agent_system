from __future__ import annotations
"""HTML Tool - Convert content to/from HTML"""

from typing import Optional, Dict, Any
from pathlib import Path
import markdown
from loguru import logger


class HTMLTool:
    """Tool for HTML operations"""
    
    def __init__(self):
        self.extensions = [".html", ".htm"]
    
    async def convert(self, content: str, output_path: Optional[Path] = None) -> str:
        """Convert content to HTML"""
        html = self._to_html(content)
        
        if output_path:
            output_path.write_text(html, encoding="utf-8")
            logger.info(f"HTML saved to {output_path}")
        
        return html
    
    async def convert_to_markdown(self, html: str) -> str:
        """Convert HTML to markdown"""
        try:
            from html2text import HTML2Text
            h = HTML2Text()
            h.ignore_links = False
            h.ignore_images = False
            return h.handle(html)
        except ImportError:
            logger.warning("html2text not installed, using fallback")
            return self._to_markdown_fallback(html)
    
    async def extract_text(self, html: str) -> str:
        """Extract plain text from HTML"""
        from bs4 import BeautifulSoup 
        soup = BeautifulSoup(html, 'html.parser')
        return soup.get_text(separator='\n', strip=True)
    
    async def generate_report_html(
        self,
        title: str,
        sections: list,
        citations: list,
    ) -> str:
        """Generate report in HTML"""
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 800px; margin: auto; padding: 20px; }}
        h1 {{ color: #2c3e50; border-bottom: 2px solid #3498db; }}
        h2 {{ color: #34495e; margin-top: 30px; }}
        .citation {{ color: #7f8c8d; font-size: 0.9em; }}
    </style>
</head>
<body>
    <h1>{title}</h1>
"""
        for section in sections:
            html += f"<h2>{section.get('title', 'Section')}</h2>\n"
            html += f"<p>{section.get('content', '')}</p>\n"
        
        if citations:
            html += "<h2>References</h2>\n<ul>\n"
            for citation in citations:
                html += f"<li>{citation.get('text', '')}</li>\n"
            html += "</ul>\n"
        
        html += "</body>\n</html>"
        
        return html
    
    def _to_html(self, content: str) -> str:
        """Convert to HTML"""
        # Try to parse as markdown first
        html = markdown.markdown(content, extensions=['extra'])
        
        return f"""<!DOCTYPE html>
<html>
<head><meta charset="UTF-8"><title>Document</title></head>
<body>
{html}
</body>
</html>"""
    
    def _to_markdown_fallback(self, html: str) -> str:
        """Fallback HTML to markdown"""
        from bs4 import BeautifulSoup 
        soup = BeautifulSoup(html, 'html.parser')
        
        # Simple conversion
        markdown_text = ""
        for element in soup.find_all(['h1', 'h2', 'h3', 'p', 'ul', 'ol']):
            if element.name.startswith('h'):
                level = int(element.name[1])
                markdown_text += '#' * level + ' ' + element.get_text() + '\n\n'
            elif element.name == 'p':
                markdown_text += element.get_text() + '\n\n'
            elif element.name in ['ul', 'ol']:
                for li in element.find_all('li'):
                    markdown_text += '- ' + li.get_text() + '\n'
                markdown_text += '\n'
        
        return markdown_text