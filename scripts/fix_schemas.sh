#!/bin/bash
# scripts/fix_schemas.sh

echo "================================================================"
echo "🔧 FIXING SCHEMAS - PRODUCTION STANDARD"
echo "================================================================"

# 1. Tạo base.py
cat > src/schemas/base.py << 'EOF'
"""Base schemas - Shared Pydantic models"""
from datetime import datetime
from typing import Optional, Generic, TypeVar, Any
from pydantic import BaseModel, Field

T = TypeVar('T')

class BaseSchema(BaseModel):
    """Base schema with common fields"""
    id: Optional[str] = Field(None, description="Unique identifier")
    created_at: Optional[datetime] = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = Field(default_factory=datetime.now)
    
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response wrapper"""
    items: list[T] = Field(default_factory=list)
    total: int = Field(0, ge=0)
    limit: int = Field(20, ge=1, le=100)
    offset: int = Field(0, ge=0)
    has_more: bool = False
    
    class Config:
        from_attributes = True
EOF

# 2. Tạo agent.py
cat > src/schemas/agent.py << 'EOF'
"""Agent schemas"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum

class AgentStatus(str, Enum):
    """Agent status"""
    REGISTERED = "registered"
    ACTIVE = "active"
    INACTIVE = "inactive"
    UNHEALTHY = "unhealthy"

class AgentDTO(BaseModel):
    """Agent data transfer object"""
    id: str = Field(..., description="Agent ID")
    name: str = Field(..., min_length=2, max_length=50)
    description: Optional[str] = Field(None, max_length=500)
    tools: List[str] = Field(default_factory=list)
    status: AgentStatus = Field(default=AgentStatus.REGISTERED)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: str = Field(..., description="Creation timestamp")
    updated_at: str = Field(..., description="Update timestamp")
    
    class Config:
        from_attributes = True

class AgentResult(BaseModel):
    """Agent execution result"""
    status: str = Field(..., description="success, failed, partial")
    output: Optional[Any] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    execution_time: float = Field(0.0, ge=0.0)
    tokens_used: int = Field(0, ge=0)
    
    class Config:
        from_attributes = True
EOF

# 3. Tạo result.py
cat > src/schemas/result.py << 'EOF'
"""Result schemas"""
from typing import Optional, Any, Dict, List
from pydantic import BaseModel, Field
from enum import Enum

class ResultStatus(str, Enum):
    """Result status"""
    SUCCESS = "success"
    PARTIAL = "partial"
    FAILED = "failed"
    PENDING = "pending"

class Result(BaseModel):
    """Generic result wrapper"""
    status: ResultStatus = Field(..., description="Result status")
    data: Optional[Any] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    execution_time: float = Field(0.0, ge=0.0)
    
    class Config:
        from_attributes = True
    
    def is_success(self) -> bool:
        return self.status == ResultStatus.SUCCESS
    
    def is_failed(self) -> bool:
        return self.status == ResultStatus.FAILED
    
    def to_dict(self) -> dict:
        return {
            "status": self.status.value,
            "data": self.data,
            "error": self.error,
            "metadata": self.metadata,
            "execution_time": self.execution_time,
        }
EOF

# 4. Tạo user.py
cat > src/schemas/user.py << 'EOF'
"""User schemas"""
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    """User role"""
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"

class UserStatus(str, Enum):
    """User status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"

class UserBase(BaseModel):
    """Base user model"""
    email: EmailStr = Field(..., description="User email")
    name: str = Field(..., min_length=1, max_length=100)
    role: UserRole = Field(default=UserRole.USER)
    status: UserStatus = Field(default=UserStatus.ACTIVE)
    
    class Config:
        from_attributes = True

class UserCreate(UserBase):
    """User creation model"""
    password: str = Field(..., min_length=8, max_length=100)

class UserUpdate(BaseModel):
    """User update model"""
    email: Optional[EmailStr] = None
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    role: Optional[UserRole] = None
    status: Optional[UserStatus] = None
    
    class Config:
        from_attributes = True

class User(UserBase):
    """Full user model"""
    id: str = Field(..., description="User ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Update timestamp")
    last_login: Optional[datetime] = None
    
    class Config:
        from_attributes = True
EOF

# 5. Tạo session.py
cat > src/schemas/session.py << 'EOF'
"""Session schemas"""
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime

class SessionCreate(BaseModel):
    """Session creation model"""
    user_id: str = Field(..., description="User ID")
    metadata: Dict[str, Any] = Field(default_factory=dict)
    expires_in: Optional[int] = Field(3600, description="Expiration in seconds")
    
    class Config:
        from_attributes = True

class Session(BaseModel):
    """Full session model"""
    id: str = Field(..., description="Session ID")
    user_id: str = Field(..., description="User ID")
    token: str = Field(..., description="Session token")
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(..., description="Creation timestamp")
    expires_at: datetime = Field(..., description="Expiration timestamp")
    is_active: bool = Field(True, description="Is session active")
    
    class Config:
        from_attributes = True
    
    def is_expired(self) -> bool:
        return datetime.now() > self.expires_at
EOF

# 6. Tạo memory.py
cat > src/schemas/memory.py << 'EOF'
"""Memory schemas"""
from typing import Optional, Any, Dict, List
from pydantic import BaseModel, Field
from datetime import datetime

class MemoryEntry(BaseModel):
    """Memory entry model"""
    id: str = Field(..., description="Memory ID")
    key: str = Field(..., description="Memory key")
    value: Any = Field(..., description="Memory value")
    type: str = Field(..., description="short, long, vector")
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Update timestamp")
    ttl: Optional[int] = Field(None, description="Time to live in seconds")
    
    class Config:
        from_attributes = True

class MemorySearchResult(BaseModel):
    """Memory search result"""
    entries: List[MemoryEntry] = Field(default_factory=list)
    total: int = Field(0, ge=0)
    query: str = Field(..., description="Search query")
    execution_time: float = Field(0.0, ge=0.0)
    
    class Config:
        from_attributes = True
EOF

# 7. Tạo cost.py
cat > src/schemas/cost.py << 'EOF'
"""Cost schemas"""
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime

class CostEntry(BaseModel):
    """Cost entry model"""
    id: str = Field(..., description="Cost entry ID")
    run_id: str = Field(..., description="Run ID")
    user_id: str = Field(..., description="User ID")
    model: str = Field(..., description="Model name")
    input_tokens: int = Field(0, ge=0)
    output_tokens: int = Field(0, ge=0)
    total_tokens: int = Field(0, ge=0)
    cost: float = Field(0.0, ge=0.0)
    currency: str = Field("USD", description="Currency")
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(..., description="Creation timestamp")
    
    class Config:
        from_attributes = True

class CostSummary(BaseModel):
    """Cost summary model"""
    user_id: str = Field(..., description="User ID")
    total_cost: float = Field(0.0, ge=0.0)
    total_tokens: int = Field(0, ge=0)
    total_runs: int = Field(0, ge=0)
    average_cost_per_run: float = Field(0.0, ge=0.0)
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    breakdown: Dict[str, float] = Field(default_factory=dict)
    
    class Config:
        from_attributes = True
EOF

# 8. Fix task.py - thêm TaskStatus
cat > src/schemas/task.py << 'EOF'
"""Task schemas"""
from typing import Optional, Any, Dict, List
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class TaskStatus(str, Enum):
    """Task status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"

class Task(BaseModel):
    """Task model"""
    id: str = Field(..., description="Task ID")
    run_id: str = Field(..., description="Run ID")
    agent: str = Field(..., description="Agent name")
    type: str = Field(..., description="Task type")
    status: TaskStatus = Field(default=TaskStatus.PENDING)
    input: Dict[str, Any] = Field(default_factory=dict)
    output: Optional[Any] = None
    error: Optional[str] = None
    priority: int = Field(0, ge=0, description="Priority (higher = more important)")
    retry_count: int = Field(0, ge=0)
    max_retries: int = Field(3, ge=0)
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Update timestamp")
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class TaskResult(BaseModel):
    """Task result model"""
    task_id: str = Field(..., description="Task ID")
    status: TaskStatus = Field(..., description="Task status")
    output: Optional[Any] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    execution_time: float = Field(0.0, ge=0.0)
    tokens_used: int = Field(0, ge=0)
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
EOF

echo ""
echo "================================================================"
echo "✅ Schemas fixed successfully!"
echo "================================================================"
echo ""
echo "📋 Files created/fixed:"
echo "  ✅ src/schemas/base.py"
echo "  ✅ src/schemas/agent.py"
echo "  ✅ src/schemas/result.py"
echo "  ✅ src/schemas/user.py"
echo "  ✅ src/schemas/session.py"
echo "  ✅ src/schemas/memory.py"
echo "  ✅ src/schemas/cost.py"
echo "  ✅ src/schemas/task.py (fixed)"
echo ""
echo "📋 Run: python scripts/validate_schemas_production.py"
echo "================================================================"