"""Chat routes"""

from fastapi import APIRouter, Depends, HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from src.schemas.chat import ChatRequest, ChatResponse
from src.gateway.dependencies.container import get_chat_service
from src.services.chat.service import ChatService
from src.core.security import verify_token
from src.shared.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/v1", tags=["chat"])
security = HTTPBearer(auto_error=False)


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    credentials: HTTPAuthorizationCredentials = Security(security),
    service: ChatService = Depends(get_chat_service),
):
    """Process chat request - requires JWT token"""
    # Token validation done by middleware, but keep for Swagger
    if credentials:
        token = credentials.credentials
        try:
            payload = verify_token(token)
            logger.debug(f"Chat request from user: {payload.get('email')}")
        except Exception as e:
            logger.error(f"Token validation failed: {e}")
    
    try:
        return await service.process(request)
    except Exception as e:
        logger.error(f"Chat failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
