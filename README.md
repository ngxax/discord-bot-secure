# Discord Bot プロジェクト

このプロジェクトは、毎日特定の時間に通知を送信するDiscord Botです。

## 機能

- 🌅 **定期通知**: 毎日設定した時刻に自動で通知を送信
- 📢 **複数通知タイプ**: 情報、警告、エラーの3種類の通知
- 👑 **管理者コマンド**: 管理者向けの管理コマンド
- 📝 **ログ機能**: 詳細なログ記録
- ⚙️ **設定管理**: 環境変数による柔軟な設定

## ファイル構成

```
discord-bot-project/
├── main.py              # メインのbotコード
├── config.py            # 設定管理
├── requirements.txt     # 依存関係
├── env.example         # 環境変数テンプレート
└── README.md           # このファイル
```

## セットアップ

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. 環境変数の設定

1. `env.example`をコピーして`.env`ファイルを作成
2. 必要な設定値を入力

```bash
cp env.example .env
```

### 3. Discord Botの作成

1. [Discord Developer Portal](https://discord.com/developers/applications)にアクセス
2. 新しいアプリケーションを作成
3. BotタブでBotを作成
4. Botトークンをコピー
5. 必要な権限を設定（Send Messages, Use Slash Commands等）

### 4. Botの起動

```bash
python main.py
```

## 設定項目

### 必須設定

- `DISCORD_BOT_TOKEN`: Discord Botのトークン

### オプション設定

- `DISCORD_GUILD_ID`: 特定のサーバーでのみ動作させる場合
- `NOTIFICATION_CHANNEL_ID`: 通知を送信するチャンネルID
- `DAILY_NOTIFICATION_TIME`: 定期通知の時刻（HH:MM形式、デフォルト: 09:00）
- `LOG_LEVEL`: ログレベル（DEBUG, INFO, WARNING, ERROR, CRITICAL）
- `LOG_FILE`: ログファイル名（デフォルト: bot.log）
- `ADMIN_USER_IDS`: 管理者ユーザーID（カンマ区切り）

## コマンド

### スラッシュコマンド

- `/ping` - Botの応答時間を測定
- `/status` - Botの状態を表示
- `/notification <message> [type]` - 手動で通知を送信（管理者のみ）
- `/set_notification_time <time>` - 定期通知の時刻を変更（管理者のみ）

### 通知タイプ

- `info` - 情報通知（緑色）
- `warning` - 警告通知（オレンジ色）
- `error` - エラー通知（赤色）

## 使用例

### 基本的な使用

1. Botを起動
2. サーバーに招待
3. 通知チャンネルを設定
4. 定期通知が自動で開始

### 管理者コマンドの使用

```
/notification 重要なお知らせがあります warning
/set_notification_time 08:30
/status
```

## ログ

Botは以下のログを記録します：

- 起動・停止ログ
- コマンド実行ログ
- エラーログ
- 通知送信ログ

ログファイルは`bot.log`（設定で変更可能）に保存されます。

## トラブルシューティング

### よくある問題

1. **Botが応答しない**
   - Botトークンが正しいか確認
   - Botに必要な権限が付与されているか確認

2. **通知が送信されない**
   - `NOTIFICATION_CHANNEL_ID`が正しく設定されているか確認
   - Botがそのチャンネルにアクセスできるか確認

3. **スラッシュコマンドが表示されない**
   - Botの権限に「Use Slash Commands」が含まれているか確認
   - コマンドの同期を待つ（数分かかる場合があります）

### ログの確認

```bash
tail -f bot.log
```

## 開発

### コード品質

- 型ヒントを使用
- docstringで関数の説明を記述
- 適切なエラーハンドリング
- 設定の外部化

### 拡張方法

1. `main.py`に新しいコマンドを追加
2. `config.py`に新しい設定項目を追加
3. 必要に応じて`requirements.txt`に依存関係を追加

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。

## 貢献

プルリクエストやイシューの報告を歓迎します。

## サポート

問題が発生した場合は、ログファイルを確認し、GitHubのIssuesで報告してください。
