import os
import logging
import httpx

logger = logging.getLogger(__name__)

DIFY_API_URL = os.getenv("DIFY_API_URL", "http://localhost/v1")
DIFY_API_KEY = os.getenv("DIFY_API_KEY", "")


async def generate_response(user_message: str) -> dict:
    """
    Difyのナレッジベースに問い合わせ、回答と信頼度を返す。
    Difyが未設定の場合はフォールバックとしてエスカレーション扱いにする。
    """
    if not DIFY_API_KEY:
        logger.warning("DIFY_API_KEY not set — returning low-confidence fallback")
        return {"answer": "", "confidence": 0.0, "reason": "Dify未設定"}

    try:
        payload = {
            "inputs": {},
            "query": user_message,
            "response_mode": "blocking",
            "user": "messenger-bot",
        }
        headers = {"Authorization": f"Bearer {DIFY_API_KEY}"}

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                f"{DIFY_API_URL}/chat-messages",
                json=payload,
                headers=headers,
            )
            resp.raise_for_status()
            data = resp.json()

        answer = data.get("answer", "")
        # Difyのretriever_resourcesから信頼度を算出（最高スコアを使用）
        resources = data.get("metadata", {}).get("retriever_resources", [])
        confidence = max((r.get("score", 0) for r in resources), default=0.0)

        return {"answer": answer, "confidence": confidence}

    except Exception as e:
        logger.error(f"Dify API error: {e}")
        return {"answer": "", "confidence": 0.0, "reason": f"Dify APIエラー: {e}"}
