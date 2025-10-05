"""
Discord Bot設定管理モジュール

このモジュールは、Discord botの設定を管理します。
環境変数から設定を読み込み、型安全な設定オブジェクトを提供します。
"""

import os
from typing import Optional, List
from dataclasses import dataclass
from dotenv import load_dotenv

# 環境変数を読み込み（.envファイルが存在する場合のみ）
if os.path.exists('.env'):
    load_dotenv()


@dataclass
class BotConfig:
    """Botの設定を管理するデータクラス"""
    
    # Bot認証情報
    token: str
    guild_id: Optional[int] = None
    
    # 通知設定
    notification_channel_id: Optional[int] = None
    daily_notification_time: str = "09:00"  # HH:MM形式
    
    # ログ設定
    log_level: str = "INFO"
    log_file: str = "bot.log"
    
    # 管理者設定
    admin_user_ids: List[int] = None
    
    def __post_init__(self):
        """初期化後の処理"""
        if self.admin_user_ids is None:
            self.admin_user_ids = []


def load_config() -> BotConfig:
    """
    環境変数から設定を読み込んでBotConfigオブジェクトを作成
    
    Returns:
        BotConfig: 設定オブジェクト
        
    Raises:
        ValueError: 必須の設定項目が不足している場合
    """
    # 必須設定の確認
    token = os.getenv("DISCORD_BOT_TOKEN")
    if not token:
        raise ValueError("DISCORD_BOT_TOKENが設定されていません")
    
    # オプション設定の読み込み
    guild_id = os.getenv("DISCORD_GUILD_ID")
    if guild_id:
        try:
            guild_id = int(guild_id)
        except ValueError:
            raise ValueError("DISCORD_GUILD_IDは整数である必要があります")
    
    notification_channel_id = os.getenv("NOTIFICATION_CHANNEL_ID")
    if notification_channel_id:
        try:
            notification_channel_id = int(notification_channel_id)
        except ValueError:
            raise ValueError("NOTIFICATION_CHANNEL_IDは整数である必要があります")
    
    # 管理者ユーザーIDの読み込み
    admin_user_ids_str = os.getenv("ADMIN_USER_IDS", "")
    admin_user_ids = []
    if admin_user_ids_str:
        try:
            admin_user_ids = [int(uid.strip()) for uid in admin_user_ids_str.split(",") if uid.strip()]
        except ValueError:
            raise ValueError("ADMIN_USER_IDSはカンマ区切りの整数リストである必要があります")
    
    return BotConfig(
        token=token,
        guild_id=guild_id,
        notification_channel_id=notification_channel_id,
        daily_notification_time=os.getenv("DAILY_NOTIFICATION_TIME", "09:00"),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        log_file=os.getenv("LOG_FILE", "bot.log"),
        admin_user_ids=admin_user_ids
    )


def validate_config(config: BotConfig) -> None:
    """
    設定の妥当性を検証
    
    Args:
        config: 検証する設定オブジェクト
        
    Raises:
        ValueError: 設定が無効な場合
    """
    # 時刻形式の検証
    try:
        hour, minute = config.daily_notification_time.split(":")
        hour = int(hour)
        minute = int(minute)
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            raise ValueError("時刻は00:00-23:59の範囲である必要があります")
    except (ValueError, AttributeError):
        raise ValueError("daily_notification_timeはHH:MM形式である必要があります")
    
    # ログレベルの検証
    valid_log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    if config.log_level.upper() not in valid_log_levels:
        raise ValueError(f"log_levelは{valid_log_levels}のいずれかである必要があります")
