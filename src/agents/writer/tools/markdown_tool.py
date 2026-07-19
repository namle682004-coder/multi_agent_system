from __future__ import annotations
"""Markdown Tool - Convert content to/from markdown"""

from typing import Optional, Dict, Any, List
import re
from pathlib import Path
from loguru import logger


class MarkdownTool:
    """Tool for markdown operations"""
    
    def __init__(self):
        self.extensions = [".md", ".markdown"]
    
    async def convert(self, content: str, output_path: Optional[Path] = None) -> str:
        """Convert content to markdown"""
        markdown = self._to_markdown(content)
        
        if output_path:
            output_path.write_text(markdown, encoding="utf-8")
            logger.info(f"✅ Markdown saved to {output_path}")
        
        return markdown
    
    async def convert_to_html(self, content: str) -> str:
        """Convert markdown to HTML"""
        try:
            import markdown
            html = markdown.markdown(
                content,
                extensions=['extra', 'codehilite', 'tables', 'fenced_code']
            )
            return self._wrap_html(html)
        except ImportError:
            logger.warning("markdown not installed, using simple conversion")
            return self._simple_markdown_to_html(content)
    
    async def extract_headings(self, content: str) -> List[Dict[str, Any]]:
        """Extract headings from markdown"""
        headings = []
        for line in content.split("\n"):
            if line.startswith("#"):
                level = len(line) - len(line.lstrip("#"))
                title = line.lstrip("#").strip()
                headings.append({
                    "level": level,
                    "title": title,
                    "anchor": title.lower().replace(" ", "-").replace(".", ""),
                })
        return headings
    
    async def extract_sections(self, content: str) -> List[Dict[str, Any]]:
        """Extract sections from markdown"""
        sections = []
        current_section = {"title": "", "content": [], "level": 1}
        
        for line in content.split("\n"):
            if line.startswith("#"):
                if current_section["title"]:
                    sections.append({
                        "title": current_section["title"],
                        "content": "\n".join(current_section["content"]).strip(),
                        "level": current_section["level"],
                    })
                level = len(line) - len(line.lstrip("#"))
                current_section = {
                    "title": line.lstrip("#").strip(),
                    "content": [],
                    "level": level,
                }
            else:
                current_section["content"].append(line)
        
        if current_section["title"]:
            sections.append({
                "title": current_section["title"],
                "content": "\n".join(current_section["content"]).strip(),
                "level": current_section["level"],
            })
        
        return sections
    
    async def generate_toc(self, content: str, max_depth: int = 3) -> str:
        """Generate table of contents"""
        headings = await self.extract_headings(content)
        filtered = [h for h in headings if h["level"] <= max_depth]
        
        if not filtered:
            return ""
        
        toc = "## Table of Contents\n\n"
        for h in filtered:
            indent = "  " * (h["level"] - 1)
            toc += f"{indent}- [{h['title']}](#{h['anchor']})\n"
        
        return toc
    
    async def extract_frontmatter(self, content: str) -> Dict[str, Any]:
        """Extract YAML frontmatter from markdown"""
        frontmatter = {}
        lines = content.split("\n")
        
        if lines and lines[0].strip() == "---":
            end_index = None
            for i, line in enumerate(lines[1:], 1):
                if line.strip() == "---":
                    end_index = i
                    break
            
            if end_index:
                import yaml
                try:
                    frontmatter = yaml.safe_load("\n".join(lines[1:end_index]))
                except:
                    pass
        
        return frontmatter
    
    async def add_frontmatter(self, content: str, frontmatter: Dict[str, Any]) -> str:
        """Add YAML frontmatter to markdown"""
        import yaml
        yaml_str = yaml.dump(frontmatter, default_flow_style=False)
        return f"---\n{yaml_str}---\n\n{content}"
    
    async def split_by_headings(self, content: str) -> List[Dict[str, str]]:
        """Split markdown into chunks by headings"""
        sections = await self.extract_sections(content)
        chunks = []
        
        for section in sections:
            if section["title"]:
                chunk = f"# {section['title']}\n\n{section['content']}"
                chunks.append({
                    "title": section["title"],
                    "content": chunk,
                    "level": section["level"],
                })
        
        return chunks
    
    async def count_words(self, content: str) -> int:
        """Count words in markdown (excluding markdown syntax)"""
        # Remove markdown syntax
        plain = self._strip_markdown(content)
        return len(plain.split())
    
    async def estimate_reading_time(self, content: str, words_per_minute: int = 200) -> int:
        """Estimate reading time in minutes"""
        word_count = await self.count_words(content)
        return max(1, round(word_count / words_per_minute))
    
    def _to_markdown(self, content: str) -> str:
        """Convert to valid markdown"""
        # Ensure proper spacing
        content = re.sub(r'\n{3,}', '\n\n', content)
        
        # Remove excessive spaces
        content = re.sub(r'[ ]{2,}', ' ', content)
        
        # Add proper headings if missing
        lines = content.split("\n")
        if lines and not lines[0].startswith("#") and not lines[0].startswith("```"):
            lines.insert(0, "# Document")
        
        return "\n".join(lines)
    
    def _strip_markdown(self, content: str) -> str:
        """Strip markdown syntax from content"""
        # Remove headings
        content = re.sub(r'^#+\s+', '', content, flags=re.MULTILINE)
        
        # Remove bold/italic
        content = re.sub(r'\*\*([^*]+)\*\*', r'\1', content)
        content = re.sub(r'\*([^*]+)\*', r'\1', content)
        content = re.sub(r'__([^_]+)__', r'\1', content)
        content = re.sub(r'_([^_]+)_', r'\1', content)
        
        # Remove code blocks
        content = re.sub(r'```.*?```', '', content, flags=re.DOTALL)
        content = re.sub(r'`([^`]+)`', r'\1', content)
        
        # Remove links
        content = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', content)
        
        # Remove images
        content = re.sub(r'!\[[^\]]*\]\([^\)]+\)', '', content)
        
        # Remove lists
        content = re.sub(r'^[\s]*[-*+]\s+', '', content, flags=re.MULTILINE)
        content = re.sub(r'^[\s]*\d+\.\s+', '', content, flags=re.MULTILINE)
        
        # Remove blockquotes
        content = re.sub(r'^>\s+', '', content, flags=re.MULTILINE)
        
        # Remove horizontal rules
        content = re.sub(r'^---$', '', content, flags=re.MULTILINE)
        
        return content.strip()
    
    def _simple_markdown_to_html(self, content: str) -> str:
        """Simple markdown to HTML conversion (fallback)"""
        html = content
        
        # Headings
        html = re.sub(r'^# (.*?)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
        html = re.sub(r'^## (.*?)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^### (.*?)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
        html = re.sub(r'^#### (.*?)$', r'<h4>\1</h4>', html, flags=re.MULTILINE)
        
        # Bold
        html = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', html)
        html = re.sub(r'__([^_]+)__', r'<strong>\1</strong>', html)
        
        # Italic
        html = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', html)
        html = re.sub(r'_([^_]+)_', r'<em>\1</em>', html)
        
        # Code
        html = re.sub(r'`([^`]+)`', r'<code>\1</code>', html)
        
        # Links
        html = re.sub(r'\[([^\]]+)\]\(([^\)]+)\)', r'<a href="\2">\1</a>', html)
        
        # Lists
        html = re.sub(r'^[-*+]\s+(.*?)$', r'<li>\1</li>', html, flags=re.MULTILINE)
        
        # Paragraphs
        html = re.sub(r'^(?!<[h|li|ul|ol])(.*?)$', r'<p>\1</p>', html, flags=re.MULTILINE)
        
        return self._wrap_html(html)
    
    def _wrap_html(self, content: str) -> str:
        """Wrap content in HTML template"""
        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Document</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 800px;
            margin: 40px auto;
            padding: 20px;
            line-height: 1.6;
            color: #333;
        }}
        h1 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
        h2 {{ color: #34495e; margin-top: 30px; border-bottom: 1px solid #ecf0f1; padding-bottom: 5px; }}
        h3 {{ color: #7f8c8d; }}
        pre {{ background: #f4f4f4; padding: 15px; border-radius: 5px; overflow-x: auto; }}
        code {{ background: #f4f4f4; padding: 2px 5px; border-radius: 3px; }}
        blockquote {{ border-left: 4px solid #3498db; padding-left: 15px; margin: 15px 0; color: #666; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px 12px; text-align: left; }}
        th {{ background: #f4f4f4; }}
        img {{ max-width: 100%; }}
    </style>
</head>
<body>
{content}
</body>
</html>"""