"""JSON serializer — handles datetime, UUID, Pydantic models."""
from __future__ import annotations

import json
import uuid
from datetime import date, datetime
from typing import Any, Optional, Type, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class _Encoder(json.JSONEncoder):
    def default(self, obj: Any) -> Any:
        if isinstance(obj, datetime):
            return obj.isoformat()
        if isinstance(obj, date):
            return obj.isoformat()
        if isinstance(obj, uuid.UUID):
            return str(obj)
        if isinstance(obj, BaseModel):
            return obj.model_dump()
        if hasattr(obj, "__dataclass_fields__"):  # dataclass
            import dataclasses
            return dataclasses.asdict(obj)
        return super().default(obj)


def serialize(obj: Any) -> str:
    """Serialize any object to a JSON string."""
    return json.dumps(obj, cls=_Encoder, ensure_ascii=False)


def deserialize(data: str, model_class: Optional[Type[T]] = None) -> Any:
    """Deserialize JSON string. If model_class given, parse into Pydantic model."""
    parsed = json.loads(data)
    if model_class is not None:
        return model_class.model_validate(parsed)
    return parsed


def to_dict(obj: Any) -> dict[str, Any]:
    """Convert any object to a plain dict."""
    if isinstance(obj, BaseModel):
        return obj.model_dump()
    if isinstance(obj, dict):
        return obj
    return json.loads(serialize(obj))
