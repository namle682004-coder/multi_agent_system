from __future__ import annotations
"""Generate idempotency keys"""
import hashlib
import json
from typing import Dict, Any

class IdempotencyKey:
    @staticmethod
    def generate(task_data: Dict[str, Any]) -> str:
        """Tạo key duy nhất từ dữ liệu task và user_id"""
        payload = json.dumps(task_data.get("payload", {}), sort_keys=True)
        content = f"{task_data.get('user_id', '')}:{payload}"
        return hashlib.sha256(content.encode()).hexdigest()
