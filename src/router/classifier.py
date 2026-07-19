"""Intent Classifier - Phân loại intent từ user message"""

import re
from typing import Dict, Any, Optional
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)


class IntentClassifier:
    """Classify user intent from message"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        logger.info("IntentClassifier initialized")
    
    async def classify(self, message: str) -> Dict[str, Any]:
        """Classify intent from message"""
        message_lower = message.lower()
        
        # === WRITE INTENT ===
        write_keywords = [
            "viết", "write", "tạo", "create", "sáng tác", "compose",
            "làm thơ", "poem", "bài văn", "essay", "bài báo", "article",
            "nội dung", "content", "đoạn văn", "paragraph"
        ]
        
        # === RESEARCH INTENT ===
        research_keywords = [
            "tìm hiểu", "research", "nghiên cứu", "study", "tìm kiếm", "search",
            "xu hướng", "trend", "phân tích", "analyze", "khám phá", "explore",
            "thông tin về", "information about", "tìm", "find"
        ]
        
        # === QUESTION INTENT ===
        question_keywords = [
            "?", "what", "why", "how", "when", "where", "who", "which",
            "là gì", "tại sao", "thế nào", "khi nào", "ở đâu", "ai"
        ]
        
        # Calculate scores
        write_score = sum(1 for kw in write_keywords if kw in message_lower)
        research_score = sum(1 for kw in research_keywords if kw in message_lower)
        question_score = sum(1 for kw in question_keywords if kw in message_lower)
        
        # Check for research pattern
        if "xu hướng" in message_lower or "trend" in message_lower:
            research_score += 3
        
        if "tìm hiểu" in message_lower or "research" in message_lower:
            research_score += 2
        
        # Determine intent
        if research_score >= write_score and research_score >= question_score:
            intent = "research"
            confidence = min(0.9, 0.5 + research_score * 0.1)
        elif write_score >= research_score and write_score >= question_score:
            intent = "write"
            confidence = min(0.9, 0.5 + write_score * 0.1)
        elif question_score >= 1:
            intent = "question"
            confidence = min(0.8, 0.4 + question_score * 0.1)
        else:
            intent = "general"
            confidence = 0.3
        
        # Extract entities
        entities = self._extract_entities(message)
        
        result = {
            "intent": intent,
            "confidence": round(confidence, 2),
            "entities": entities,
            "scores": {
                "write": write_score,
                "research": research_score,
                "question": question_score
            }
        }
        
        logger.info(f"Intent: {result['intent']} (confidence: {result['confidence']:.2f})")
        return result
    
    def _extract_entities(self, message: str) -> Dict[str, Any]:
        """Extract entities from message"""
        entities = {}
        
        # Extract topic
        topic_patterns = [
            r"về\s+([a-zA-Z0-9\s]+)",
            r"about\s+([a-zA-Z0-9\s]+)",
            r"tìm hiểu\s+([a-zA-Z0-9\s]+)",
            r"nghiên cứu\s+([a-zA-Z0-9\s]+)",
        ]
        for pattern in topic_patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                entities["topic"] = match.group(1).strip()
                break
        
        # Extract language
        if "tiếng việt" in message.lower() or "vietnamese" in message.lower():
            entities["language"] = "vi"
        elif "english" in message.lower() or "tiếng anh" in message.lower():
            entities["language"] = "en"
        
        return entities
