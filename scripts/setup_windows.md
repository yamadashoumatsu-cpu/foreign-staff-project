# Windows PC セットアップガイド
## RTX 5060 Ti + WSL2 + Docker GPU対応環境

---

## ステップ1：NVIDIAドライバの確認・更新

1. `Win + X` → 「デバイスマネージャー」
2. 「ディスプレイアダプター」→ RTX 5060 Ti を右クリック → 「ドライバーの更新」
3. または https://www.nvidia.com/drivers から最新ドライバをインストール

確認コマンド（PowerShellで）:
```powershell
nvidia-smi
```
バージョンが表示されればOK。

---

## ステップ2：WSL2のインストール

PowerShellを**管理者として実行**し、以下を入力:

```powershell
wsl --install
```

再起動後、Ubuntuが起動したらユーザー名とパスワードを設定する。

確認:
```powershell
wsl --version
```

---

## ステップ3：Docker Desktopのインストール

1. https://www.docker.com/products/docker-desktop からダウンロード
2. インストール時に「Use WSL2 instead of Hyper-V」を選択
3. インストール後、Docker Desktop を起動
4. Settings → Resources → WSL Integration → Ubuntuを有効化

確認（PowerShellまたはWSL2ターミナルで）:
```bash
docker --version
docker compose version
```

---

## ステップ4：NVIDIA Container Toolkit（Docker GPU対応）

WSL2のUbuntuターミナルで実行:

```bash
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey \
  | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg

curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list \
  | sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' \
  | sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo service docker restart
```

確認（GPUがDockerから見えるか）:
```bash
docker run --rm --gpus all nvidia/cuda:12.3.0-base-ubuntu22.04 nvidia-smi
```

---

## ステップ5：プロジェクトのセットアップ

WSL2のUbuntuターミナルで実行:

```bash
# GitHubからコードを取得
cd ~
git clone https://github.com/yamadashoumatsu-cpu/foreign-staff-project.git
cd foreign-staff-project

# 設定ファイルを作成
cp config/env/.env.example config/env/.env
# .envの内容は別途記載（APIキー等を入力）

# GPU対応でコンテナ起動
docker compose -f docker-compose.local.yml up -d --build

# OllamaにAIモデルをダウンロード（qwen2.5:14b推奨）
docker exec vns-ollama ollama pull qwen2.5:14b
```

---

## ステップ6：Cloudflare Tunnelのセットアップ

VPSとWindows PCをつなぐトンネルの設定（詳細は別ドキュメント）

```bash
# cloudflaredのインストール
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared-linux-amd64.deb

# ログイン（ブラウザが開く）
cloudflared tunnel login

# トンネル作成
cloudflared tunnel create vns-bot

# トンネル起動（VPSのWebhookサーバーへ転送）
cloudflared tunnel run --url http://localhost:8000 vns-bot
```

---

## AIモデルの選択（RTX 5060 Ti 16GB向け）

| モデル | VRAM使用量 | 日越対応 | 推奨用途 |
|---|---|---|---|
| **qwen2.5:14b** | 約9GB | ◎ 優秀 | **メイン推奨** |
| llama3.1:8b | 約5GB | ○ 良好 | 軽量・高速 |
| gemma3:12b | 約8GB | ○ 良好 | 補助用途 |

RTX 5060 Ti 16GBなら**qwen2.5:14b**が最適。
日本語・ベトナム語の両方に強く、16GBのVRAMに余裕で収まります。
