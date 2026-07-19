from __future__ import annotations
"""PDF Tool - Generate PDF from content"""

from typing import Optional, Dict, Any, List
from pathlib import Path
import tempfile
import re
from loguru import logger


class PDFTool:
    """Tool for PDF operations"""
    
    def __init__(self):
        self.extensions = [".pdf"]
    
    async def convert(self, content: str, output_path: Optional[Path] = None) -> str:
        """Convert content to PDF"""
        # Try multiple methods
        methods = [
            self._convert_weasyprint,
            self._convert_reportlab,
            self._convert_fallback,
        ]
        
        for method in methods:
            try:
                result = await method(content, output_path)
                if result:
                    return result
            except Exception as e:
                logger.warning(f"PDF conversion method failed: {e}")
                continue
        
        # Ultimate fallback
        return await self._convert_fallback(content, output_path)
    
    async def _convert_weasyprint(self, content: str, output_path: Optional[Path]) -> str:
        """Convert using weasyprint"""
        try:
            from weasyprint import HTML
            from weasyprint.text.fonts import FontConfiguration
            
            # Convert markdown-like content to HTML
            html_content = await self._markdown_to_html(content)
            
            font_config = FontConfiguration()
            
            if output_path:
                HTML(string=html_content).write_pdf(
                    output_path,
                    font_config=font_config,
                    stylesheets=[await self._get_default_css()]
                )
                logger.info(f"✅ PDF saved to {output_path}")
                return str(output_path)
            else:
                with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
                    HTML(string=html_content).write_pdf(
                        f.name,
                        font_config=font_config,
                        stylesheets=[await self._get_default_css()]
                    )
                    return f.name
        except ImportError:
            logger.warning("weasyprint not installed")
            return None
        except Exception as e:
            logger.warning(f"weasyprint failed: {e}")
            return None
    
    async def _convert_reportlab(self, content: str, output_path: Optional[Path]) -> str:
        """Convert using reportlab (fallback)"""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_CENTER, TA_LEFT
            
            if not output_path:
                output_path = Path(tempfile.mktemp(suffix=".pdf"))
            
            doc = SimpleDocTemplate(str(output_path), pagesize=letter)
            styles = getSampleStyleSheet()
            
            # Add custom styles
            styles.add(ParagraphStyle(
                name='CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                alignment=TA_CENTER,
                spaceAfter=30,
            ))
            styles.add(ParagraphStyle(
                name='CustomBody',
                parent=styles['Normal'],
                fontSize=12,
                alignment=TA_LEFT,
                spaceAfter=12,
            ))
            
            # Process content
            story = []
            lines = content.split('\n')
            
            for line in lines:
                line = line.strip()
                if not line:
                    story.append(Spacer(1, 12))
                    continue
                
                if line.startswith('# '):
                    story.append(Paragraph(line[2:], styles['CustomTitle']))
                elif line.startswith('## '):
                    story.append(Paragraph(line[3:], styles['Heading2']))
                elif line.startswith('### '):
                    story.append(Paragraph(line[4:], styles['Heading3']))
                elif line.startswith('- ') or line.startswith('* '):
                    story.append(Paragraph(f"• {line[2:]}", styles['CustomBody']))
                else:
                    story.append(Paragraph(line, styles['CustomBody']))
            
            doc.build(story)
            logger.info(f"✅ PDF saved to {output_path} (reportlab)")
            return str(output_path)
            
        except ImportError:
            logger.warning("reportlab not installed")
            return None
        except Exception as e:
            logger.warning(f"reportlab failed: {e}")
            return None
    
    async def _convert_fallback(self, content: str, output_path: Optional[Path]) -> str:
        """Fallback PDF conversion - save as text"""
        if not output_path:
            output_path = Path(tempfile.mktemp(suffix=".pdf"))
        
        # Write as text file with .pdf extension
        output_path.write_text(content, encoding="utf-8")
        logger.warning(f"⚠️ PDF fallback: saved as text to {output_path}")
        return str(output_path)
    
    async def extract_text(self, pdf_path: Path) -> str:
        """Extract text from PDF"""
        # Try multiple methods
        methods = [
            self._extract_pypdf2,
            self._extract_pdfplumber,
        ]
        
        for method in methods:
            try:
                result = await method(pdf_path)
                if result:
                    return result
            except Exception as e:
                logger.warning(f"Extract method failed: {e}")
                continue
        
        return ""
    
    async def _extract_pypdf2(self, pdf_path: Path) -> str:
        """Extract using PyPDF2"""
        try:
            import PyPDF2
            reader = PyPDF2.PdfReader(str(pdf_path))
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except ImportError:
            return None
        except Exception as e:
            logger.warning(f"PyPDF2 extraction failed: {e}")
            return None
    
    async def _extract_pdfplumber(self, pdf_path: Path) -> str:
        """Extract using pdfplumber"""
        try:
            import pdfplumber
            text = ""
            with pdfplumber.open(str(pdf_path)) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() or "" + "\n"
            return text
        except ImportError:
            return None
        except Exception as e:
            logger.warning(f"pdfplumber extraction failed: {e}")
            return None
    
    async def merge_pdfs(self, pdf_paths: List[Path], output_path: Path) -> bool:
        """Merge multiple PDFs"""
        try:
            import PyPDF2
            merger = PyPDF2.PdfMerger()
            for path in pdf_paths:
                if path.exists():
                    merger.append(str(path))
            merger.write(str(output_path))
            merger.close()
            return True
        except Exception as e:
            logger.error(f"Failed to merge PDFs: {e}")
            return False
    
    async def create_from_html(self, html_content: str, output_path: Optional[Path] = None) -> str:
        """Create PDF from HTML content"""
        try:
            from weasyprint import HTML
            from weasyprint.text.fonts import FontConfiguration
            
            font_config = FontConfiguration()
            
            if output_path:
                HTML(string=html_content).write_pdf(
                    output_path,
                    font_config=font_config,
                )
                return str(output_path)
            else:
                with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
                    HTML(string=html_content).write_pdf(
                        f.name,
                        font_config=font_config,
                    )
                    return f.name
        except ImportError:
            logger.warning("weasyprint not installed for HTML to PDF")
            return None
    
    async def _markdown_to_html(self, content: str) -> str:
        """Convert markdown-like content to HTML"""
        import markdown
        
        # Convert markdown to HTML
        html = markdown.markdown(
            content,
            extensions=['extra', 'codehilite', 'tables']
        )
        
        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Document</title>
    <style>
        body {{
            font-family: 'Helvetica', 'Arial', sans-serif;
            max-width: 800px;
            margin: 40px auto;
            padding: 20px;
            line-height: 1.6;
            color: #333;
        }}
        h1 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
        h2 {{ color: #34495e; margin-top: 30px; border-bottom: 1px solid #ecf0f1; padding-bottom: 5px; }}
        h3 {{ color: #7f8c8d; }}
        h4 {{ color: #95a5a6; }}
        p {{ margin: 10px 0; }}
        ul, ol {{ margin: 10px 0; padding-left: 25px; }}
        li {{ margin: 5px 0; }}
        pre {{ background: #f4f4f4; padding: 15px; border-radius: 5px; overflow-x: auto; }}
        code {{ background: #f4f4f4; padding: 2px 5px; border-radius: 3px; font-family: 'Courier New', monospace; }}
        blockquote {{ border-left: 4px solid #3498db; padding-left: 15px; margin: 15px 0; color: #666; }}
        table {{ border-collapse: collapse; width: 100%; margin: 15px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px 12px; text-align: left; }}
        th {{ background: #f4f4f4; }}
        .citation {{ color: #7f8c8d; font-size: 0.9em; }}
        .executive-summary {{ background: #f8f9fa; padding: 20px; border-left: 4px solid #3498db; margin: 20px 0; }}
        @media print {{
            body {{ margin: 20px; }}
            .no-print {{ display: none; }}
        }}
    </style>
</head>
<body>
{html}
</body>
</html>"""
    
    async def _get_default_css(self) -> str:
        """Get default CSS for PDF"""
        return """
        @page {
            margin: 2cm;
        }
        body {
            font-family: Helvetica, Arial, sans-serif;
            font-size: 12pt;
            line-height: 1.5;
            color: #333;
        }
        h1 { font-size: 24pt; color: #2c3e50; }
        h2 { font-size: 18pt; color: #34495e; }
        h3 { font-size: 14pt; color: #7f8c8d; }
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #ddd; padding: 5px; }
        th { background: #f0f0f0; }
        .executive-summary { background: #f8f9fa; padding: 10px; border-left: 3px solid #3498db; }
        """