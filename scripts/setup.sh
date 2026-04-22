#!/bin/bash
# VNS AI Bot — 初期セットアップスクリプト

set -e

echo "=== VNSサービス AIボット セットアップ ==="

# .envファイルの準備
if [ ! -f config/env/.env ]; then
  cp config/env/.env.example config/env/.env
  echo "✅ config/env/.env を作成しました。APIキーを入力してください。"
else
  echo "⏭️  config/env/.env はすでに存在します。"
fi

# Dockerの起動
echo ""
echo "=== DockerでOllama・Webhookサーバーを起動します ==="
docker compose up -d --build

# Ollamaモデルのダウンロード（gemma3：日越対応）
echo ""
echo "=== AIモデル(gemma3)をダウンロードします（数分かかります）==="
docker compose exec ollama ollama pull gemma3

echo ""
echo "✅ セットアップ完了！"
echo ""
echo "次のステップ:"
echo "  1. config/env/.env にAPIキーを入力"
echo "  2. Difyを https://github.com/langgenius/dify の手順でインストール"
echo "  3. ngrok http 8000 でテスト用の公開URLを取得"
echo "  4. FacebookデベロッパーポータルでWebhook URLを登録"
