from __future__ import annotations
"""
Sessions routes — generic CRUD trên agent run (status check, cancel),
áp dụng cho mọi agent_type, không riêng cho research/documents. Đây là
thin proxy thật (khác documents/research) vì action ở đây không cần
xử lý gì thêm ngoài forward.
"""

from fastapi import APIRouter, Depends, HTTPException, status

from gateway.clients.orchestrator_client import OrchestratorClient, OrchestratorError, get_orchestrator_client

from .dependencies import get_current_actor
from .schemas import RunStatusResponse

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.get("/{run_id}", response_model=RunStatusResponse)
async def get_session_status(
    run_id: str,
    current_actor=Depends(get_current_actor),
    orchestrator: OrchestratorClient = Depends(get_orchestrator_client),
) -> RunStatusResponse:
    try:
        result = await orchestrator.get_run_status(run_id)
    except OrchestratorError as e:
        status_code = e.status_code or status.HTTP_503_SERVICE_UNAVAILABLE
        raise HTTPException(status_code=status_code, detail=str(e))

    return RunStatusResponse(**result)


@router.post("/{run_id}/cancel", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_session(
    run_id: str,
    current_actor=Depends(get_current_actor),
    orchestrator: OrchestratorClient = Depends(get_orchestrator_client),
) -> None:
    try:
        await orchestrator.cancel_run(run_id)
    except OrchestratorError as e:
        status_code = e.status_code or status.HTTP_503_SERVICE_UNAVAILABLE
        raise HTTPException(status_code=status_code, detail=str(e))