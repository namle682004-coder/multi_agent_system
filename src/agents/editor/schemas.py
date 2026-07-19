"""Editor Agent Schemas"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class EditorInput(BaseModel):
    content: str = Field(..., min_length=1, description="Content to edit")
    style: Optional[str] = Field("formal", description="Target style")
    check_grammar: Optional[bool] = Field(True, description="Check grammar")
    improve_style: Optional[bool] = Field(True, description="Improve style")
    fix_structure: Optional[bool] = Field(True, description="Fix structure")
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": "This is a sample text to edit.",
                "style": "formal",
                "check_grammar": True
            }
        }

class EditorOutput(BaseModel):
    original_content: str = Field(..., description="Original content")
    edited_content: str = Field(..., description="Edited content")
    changes: List[str] = Field(default_factory=list, description="List of changes")
    grammar_issues: List[str] = Field(default_factory=list)
    style_improvements: List[str] = Field(default_factory=list)
    quality_score: float = Field(..., ge=0.0, le=1.0)
    tokens_used: int = 0
    execution_time: float = 0.0
    
    class Config:
        json_schema_extra = {
            "example": {
                "original_content": "This is a sample text.",
                "edited_content": "This is a refined sample text.",
                "changes": ["Fixed grammar", "Improved style"],
                "grammar_issues": ["Missing comma"],
                "style_improvements": ["Made more formal"],
                "quality_score": 0.85,
                "tokens_used": 200,
                "execution_time": 1.5
            }
        }
