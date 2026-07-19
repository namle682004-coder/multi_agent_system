from __future__ import annotations
"""DOCX Tool - Generate Word documents"""

from typing import Optional, Dict, Any, List
from pathlib import Path

from sympy import re
from loguru import logger


class DocxTool:
    """Tool for DOCX operations"""
    
    def __init__(self):
        self.extensions = [".docx"]
    
    async def convert(self, content: str, output_path: Optional[Path] = None) -> str:
        """Convert content to DOCX"""
        try:
            from docx import Document
            from docx.shared import Pt, Inches
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            
            doc = Document()
            
            # Process content line by line
            lines = content.split("\n")
            i = 0
            
            while i < len(lines):
                line = lines[i].strip()
                
                if not line:
                    i += 1
                    continue
                
                # Title (level 0)
                if line.startswith("# ") and not line.startswith("##"):
                    title = line[2:].strip()
                    heading = doc.add_heading(title, 0)
                    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    i += 1
                
                # Heading 1 (##)
                elif line.startswith("## "):
                    doc.add_heading(line[3:].strip(), 1)
                    i += 1
                
                # Heading 2 (###)
                elif line.startswith("### "):
                    doc.add_heading(line[4:].strip(), 2)
                    i += 1
                
                # Heading 3 (####)
                elif line.startswith("#### "):
                    doc.add_heading(line[5:].strip(), 3)
                    i += 1
                
                # List items
                elif line.startswith("- ") or line.startswith("* "):
                    doc.add_paragraph(line[2:].strip(), style='List Bullet')
                    i += 1
                
                # Numbered list
                elif re.match(r'^\d+\.\s+', line):
                    doc.add_paragraph(re.sub(r'^\d+\.\s+', '', line), style='List Number')
                    i += 1
                
                # Code block
                elif line.startswith("```"):
                    code_lines = []
                    i += 1
                    while i < len(lines) and not lines[i].strip().startswith("```"):
                        code_lines.append(lines[i])
                        i += 1
                    if code_lines:
                        p = doc.add_paragraph()
                        run = p.add_run("\n".join(code_lines))
                        run.font.name = 'Courier New'
                        run.font.size = Pt(10)
                    i += 1  # Skip closing ```
                
                # Quote
                elif line.startswith(">"):
                    doc.add_paragraph(line[1:].strip(), style='Quote')
                    i += 1
                
                # Normal paragraph
                else:
                    # Check if it's a table
                    if "|" in line and "---" not in line:
                        table_lines = [line]
                        i += 1
                        while i < len(lines) and "|" in lines[i]:
                            table_lines.append(lines[i])
                            i += 1
                        await self._add_table(doc, table_lines)
                    else:
                        doc.add_paragraph(line)
                        i += 1
            
            # Save
            if output_path:
                doc.save(str(output_path))
                logger.info(f"✅ DOCX saved to {output_path}")
                return str(output_path)
            else:
                import tempfile
                with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
                    doc.save(f.name)
                    return f.name
                    
        except ImportError:
            logger.warning("python-docx not installed, using fallback")
            return await self._convert_fallback(content, output_path)
        except Exception as e:
            logger.error(f"DOCX conversion failed: {e}")
            return await self._convert_fallback(content, output_path)
    
    async def _add_table(self, doc, table_lines: List[str]) -> None:
        """Add table to document"""
        try:
            from docx.shared import Pt
            
            # Parse table
            rows = []
            for line in table_lines:
                cells = [cell.strip() for cell in line.split("|")[1:-1]]
                if cells:
                    rows.append(cells)
            
            if not rows:
                return
            
            # Create table
            table = doc.add_table(rows=len(rows), cols=len(rows[0]))
            table.style = 'Table Grid'
            
            # Fill table
            for i, row_data in enumerate(rows):
                for j, cell_data in enumerate(row_data):
                    if j < len(table.rows[i].cells):
                        table.rows[i].cells[j].text = cell_data
            
            # Style header row
            for cell in table.rows[0].cells:
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.font.bold = True
        except Exception as e:
            logger.warning(f"Failed to add table: {e}")
    
    async def _convert_fallback(self, content: str, output_path: Optional[Path]) -> str:
        """Fallback DOCX conversion - save as text"""
        if not output_path:
            import tempfile
            output_path = Path(tempfile.mktemp(suffix=".docx"))
        
        output_path.write_text(content, encoding="utf-8")
        logger.warning(f"⚠️ DOCX fallback: saved as text to {output_path}")
        return str(output_path)
    
    async def extract_text(self, docx_path: Path) -> str:
        """Extract text from DOCX"""
        try:
            from docx import Document
            doc = Document(str(docx_path))
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            logger.error(f"Failed to extract text from DOCX: {e}")
            return ""
    
    async def extract_tables(self, docx_path: Path) -> List[List[List[str]]]:
        """Extract tables from DOCX"""
        try:
            from docx import Document
            doc = Document(str(docx_path))
            tables = []
            
            for table in doc.tables:
                table_data = []
                for row in table.rows:
                    row_data = []
                    for cell in row.cells:
                        row_data.append(cell.text.strip())
                    table_data.append(row_data)
                tables.append(table_data)
            
            return tables
        except Exception as e:
            logger.error(f"Failed to extract tables: {e}")
            return []
    
    async def create_report_docx(
        self,
        title: str,
        sections: List[Dict],
        citations: List[Dict],
        output_path: Path,
    ) -> bool:
        """Create report as DOCX"""
        try:
            from docx import Document
            from docx.shared import Pt, Inches
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            
            doc = Document()
            
            # Title
            title_heading = doc.add_heading(title, 0)
            title_heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # Add spacing
            doc.add_paragraph()
            
            # Sections
            for i, section in enumerate(sections, 1):
                doc.add_heading(f"{i}. {section.get('title', 'Section')}", 1)
                
                # Content with paragraphs
                content = section.get('content', '')
                for para in content.split('\n\n'):
                    if para.strip():
                        doc.add_paragraph(para.strip())
                
                doc.add_paragraph()  # Spacing
            
            # Citations
            if citations:
                doc.add_page_break()
                doc.add_heading('References', 1)
                for citation in citations:
                    doc.add_paragraph(citation.get('text', ''), style='List Bullet')
            
            doc.save(str(output_path))
            logger.info(f"✅ Report DOCX saved to {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create report DOCX: {e}")
            return False
    
    async def merge_docx(self, docx_paths: List[Path], output_path: Path) -> bool:
        """Merge multiple DOCX files"""
        try:
            from docx import Document
            
            merged = Document()
            
            for path in docx_paths:
                if not path.exists():
                    continue
                
                doc = Document(str(path))
                
                # Copy all elements
                for element in doc.element.body:
                    merged.element.body.append(element)
                
                # Add page break between documents
                merged.add_page_break()
            
            merged.save(str(output_path))
            logger.info(f"✅ Merged DOCX saved to {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to merge DOCX: {e}")
            return False