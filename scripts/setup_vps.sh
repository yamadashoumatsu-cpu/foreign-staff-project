#!/bin/bash
# VNS Staff Bot — XServer VPS初期セットアップスクリプト
# 実行方法: bash setup_vps.sh

set -e
echo "================================================"
echo "  VNSサービス AIボット VPSセットアップ開始"
echo "================================================"

# Dockerインストール
echo ""
echo "▶ 1/5 Dockerをインストールしています..."
apt-get update -q
apt-get install -y -q git curl
curl -fsSL https://get.docker.com | sh
apt-get install -y -q docker-compose-plugin
systemctl enable docker
systemctl start docker
echo "✅ Docker インストール完了"

# GitHubからコードを取得
echo ""
echo "▶ 2/5 GitHubからコードを取得しています..."
cd /opt
if [ -d "foreign-staff-project" ]; then
  cd foreign-staff-project && git pull
else
  git clone https://github.com/yamadashoumatsu-cpu/foreign-staff-project.git
  cd foreign-staff-project
fi
echo "✅ コード取得完了"

# .envファイルの作成
echo ""
echo "▶ 3/5 設定ファイルを作成しています..."
cp config/env/.env.example config/env/.env
cat > config/env/.env << 'ENVEOF'
MESSENGER_PAGE_ACCESS_TOKEN=EAAM262fxuugBRd88eo8P7DG0vFucgNFzsaRK7d56rhed8DuHQh7vwO1VH2BWe5dCDnzcTsJVZArAu22FV1J9zPQUInqu6T900ESZBbGnbmaPHvqnwaJik0ZBKFAoulU2KoxTLhUDRgO0OOLw7UMDmDqWnnj464ED5ZAjV3rdX8h6F9tyRx4pCOgHFfl5Cv5VIxsphgZDZD
MESSENGER_VERIFY_TOKEN=vns2026verify
MESSENGER_APP_SECRET=c12d866bfe89b966ffa391e605c39dce
ESCALATION_RECIPIENT_ID=your_messenger_psid_here
DIFY_API_URL=http://host-gateway:3000/v1
DIFY_API_KEY=your_dify_api_key_here
DIFY_KNOWLEDGE_BASE_ID=your_knowledge_base_id_here
OLLAMA_BASE_URL=http://host-gateway:11434
OLLAMA_MODEL=gemma3
ANTHROPIC_API_KEY=your_anthropic_api_key_here
AUTO_REPLY_CONFIDENCE_THRESHOLD=0.75
LOG_LEVEL=INFO
ENVEOF
echo "✅ 設定ファイル作成完了"

# Dockerコンテナ起動
echo ""
echo "▶ 4/5 Webhookサーバーを起動しています..."
docker compose up -d --build
echo "✅ サーバー起動完了"

# ファイアウォール設定（ポート8000を開放）
echo ""
echo "▶ 5/5 ファイアウォールを設定しています..."
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw allow 8000/tcp
ufw --force enable
echo "✅ ファイアウォール設定完了"

echo ""
echo "================================================"
echo "  セットアップ完了！"
echo ""
echo "  サーバーステータス確認:"
echo "  docker compose ps"
echo ""
echo "  ログ確認:"
echo "  docker compose logs -f"
echo "================================================"
