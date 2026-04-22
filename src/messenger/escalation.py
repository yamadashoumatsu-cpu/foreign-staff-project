import os
import logging
import httpx

logger = logging.getLogger(__name__)


async def escalate(sender_id: str, original_message: str, reason: str):
    """
    担当者のMessengerへエスカレーション通知を送る（選択肢A）。
    ESCALATION_RECIPIENT_ID に担当者のMessenger IDを設定すること。
    """
    recipient_id = os.getenv("ESCALATION_RECIPIENT_ID")
    token = os.getenv("MESSENGER_PAGE_ACCESS_TOKEN")

    if not recipient_id or not token:
        logger.error("Escalation config missing: ESCALATION_RECIPIENT_ID or PAGE_ACCESS_TOKEN not set")
        return

    # 個人を特定できないよう sender_id は末尾4桁のみ表示
    masked_id = "***" + sender_id[-4:]

    notification = (
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "🔔 対応が必要な問い合わせ\n"
        f"送信者ID: {masked_id}\n"
        f"内容: {original_message[:100]}{'...' if len(original_message) > 100 else ''}\n"
        f"理由: {reason}\n"
        "━━━━━━━━━━━━━━━━━━━━━"
    )

    url = f"https://graph.facebook.com/v19.0/me/messages?access_token={token}"
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": notification},
        "messaging_type": "MESSAGE_TAG",
        "tag": "ACCOUNT_UPDATE",
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
        logger.info(f"Escalation sent for {masked_id}")
    except Exception as e:
        logger.error(f"Failed to send escalation: {e}")
