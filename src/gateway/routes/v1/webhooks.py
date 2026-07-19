from __future__ import annotations
"""
Webhook routes — KHÔNG dùng get_current_user/get_current_actor vì caller
là hệ thống bên ngoài (không phải user đăng nhập). Path /v1/webhooks/*
nằm trong PUBLIC_PATH_PREFIXES của AuthEnforcementMiddleware — auth được
thực hiện ở ĐÂY bằng HMAC signature verification, riêng cho từng provider.

TODO: webhook secret cho từng provider (Stripe, GitHub...) đọc qua env.
Hiện chỉ làm ví dụ generic — wire thêm route riêng cho provider cụ thể
khi biết mày cần tích hợp với cái gì.
"""

import hashlib
import hmac
import os

from fastapi import APIRouter, HTTPException, Request, status

from core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/webhooks", tags=["webhooks"])

WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "")


def _verify_hmac_signature(payload: bytes, signature_header: str, secret: str) -> bool:
    """
    Generic HMAC-SHA256 verification. Nhiều provider (GitHub, Stripe) có
    format header hơi khác nhau (ví dụ Stripe: "t=...,v1=..."), đây là
    verification chung nhất — customize lại theo provider thật khi biết.
    """
    if not secret:
        logger.error("WEBHOOK_SECRET không được set — từ chối toàn bộ webhook")
        return False

    expected = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature_header)


@router.post("/generic", status_code=status.HTTP_204_NO_CONTENT)
async def handle_generic_webhook(request: Request) -> None:
    body = await request.body()
    signature = request.headers.get("X-Webhook-Signature", "")

    if not _verify_hmac_signature(body, signature, WEBHOOK_SECRET):
        logger.warning("webhook signature verification failed from %s", request.client.host if request.client else "?")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid signature")

    # TODO: parse payload và forward vào Workflow Agent (xem doc kiến
    # trúc — Workflow Agent xử lý trigger từ webhook). Cần biết payload
    # schema thật của provider để viết tiếp phần này.
    logger.info("received verified webhook, payload size=%d bytes", len(body))