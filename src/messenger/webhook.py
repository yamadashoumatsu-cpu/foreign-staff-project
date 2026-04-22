import hmac
import hashlib
import os
import logging
from fastapi import APIRouter, Request, HTTPException, Query
from responder import generate_response
from escalation import escalate

logger = logging.getLogger(__name__)
router = APIRouter()

VERIFY_TOKEN = os.getenv("MESSENGER_VERIFY_TOKEN")
APP_SECRET = os.getenv("MESSENGER_APP_SECRET", "")


@router.get("/webhook")
async def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
):
    """Facebookがwebhook登録時に呼び出す確認エンドポイント"""
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        logger.info("Webhook verified successfully")
        return int(hub_challenge)
    raise HTTPException(status_code=403, detail="Verification token mismatch")


@router.post("/webhook")
async def receive_message(request: Request):
    """Messengerからのメッセージを受信する"""
    body = await request.body()

    # Facebookからのリクエストであることを署名で検証
    signature = request.headers.get("X-Hub-Signature-256", "")
    expected = "sha256=" + hmac.new(
        APP_SECRET.encode(), body, hashlib.sha256
    ).hexdigest()
    if APP_SECRET and not hmac.compare_digest(signature, expected):
        raise HTTPException(status_code=403, detail="Invalid signature")

    data = await request.json()
    if data.get("object") != "page":
        return {"status": "ignored"}

    for entry in data.get("entry", []):
        for event in entry.get("messaging", []):
            sender_id = event.get("sender", {}).get("id")
            message = event.get("message", {})
            text = message.get("text")

            if not text or not sender_id:
                continue

            logger.info(f"Message from {sender_id}: {text[:50]}...")
            await handle_message(sender_id, text)

    return {"status": "ok"}


async def handle_message(sender_id: str, text: str):
    """メッセージを処理し、自動応答またはエスカレーションする"""
    result = await generate_response(text)

    if result["confidence"] >= float(os.getenv("AUTO_REPLY_CONFIDENCE_THRESHOLD", "0.75")):
        await send_reply(sender_id, result["answer"])
        logger.info(f"Auto-replied to {sender_id} (confidence={result['confidence']:.2f})")
    else:
        # 信頼度が低い場合はエスカレーション
        await send_reply(
            sender_id,
            "ご質問ありがとうございます。担当者が確認してご連絡します。少々お待ちください。\n"
            "Cảm ơn bạn đã liên hệ. Nhân viên phụ trách sẽ xem xét và liên lạc với bạn. Vui lòng chờ một chút."
        )
        await escalate(sender_id, text, result.get("reason", "信頼度不足"))
        logger.info(f"Escalated message from {sender_id} (confidence={result['confidence']:.2f})")


async def send_reply(recipient_id: str, text: str):
    """Messenger APIでメッセージを送信する"""
    import httpx
    token = os.getenv("MESSENGER_PAGE_ACCESS_TOKEN")
    url = f"https://graph.facebook.com/v19.0/me/messages?access_token={token}"
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": text},
        "messaging_type": "RESPONSE",
    }
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, json=payload, timeout=10.0)
        resp.raise_for_status()
