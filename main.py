"""
Discord Bot メインファイル

このファイルは、Discord botのメイン機能を実装します。
- 毎日特定の時間に通知送信
- 複数の通知タイプ（情報、警告、エラー）
- 管理者向けコマンド
- ログ機能
"""

import asyncio
import logging
import sys
from datetime import datetime, time
from typing import Optional, Dict, Any
import discord
from discord.ext import commands, tasks
from discord import app_commands

from config import load_config, validate_config, BotConfig


class NotificationBot(commands.Bot):
    """通知機能付きDiscord Bot"""
    
    def __init__(self, config: BotConfig):
        """
        Botの初期化
        
        Args:
            config: Botの設定オブジェクト
        """
        intents = discord.Intents.default()
        intents.message_content = True
        intents.guilds = True
        intents.members = True
        
        super().__init__(
            command_prefix='!',
            intents=intents,
            help_command=None
        )
        
        self.config = config
        self.logger = self._setup_logging()
        
    def _setup_logging(self) -> logging.Logger:
        """
        ログ設定を行う
        
        Returns:
            logging.Logger: 設定済みのロガー
        """
        logger = logging.getLogger('discord_bot')
        logger.setLevel(getattr(logging, self.config.log_level.upper()))
        
        # ファイルハンドラー
        file_handler = logging.FileHandler(self.config.log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # コンソールハンドラー
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        
        # フォーマッター
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        return logger
    
    async def on_ready(self):
        """Botが起動した時の処理"""
        self.logger.info(f'{self.user}としてログインしました')
        self.logger.info(f'Bot ID: {self.user.id}')
        
        # スラッシュコマンドの同期
        try:
            synced = await self.tree.sync()
            self.logger.info(f'{len(synced)}個のスラッシュコマンドを同期しました')
        except Exception as e:
            self.logger.error(f'スラッシュコマンドの同期に失敗しました: {e}')
        
        # 定期通知タスクの開始
        if not self.daily_notification.is_running():
            self.daily_notification.start()
            self.logger.info('定期通知タスクを開始しました')
    
    async def on_command_error(self, ctx: commands.Context, error: commands.CommandError):
        """コマンドエラーの処理"""
        if isinstance(error, commands.CommandNotFound):
            return
        
        self.logger.error(f'コマンドエラー: {error}')
        await ctx.send(f'エラーが発生しました: {error}')
    
    @tasks.loop(time=time(9, 0))  # デフォルトは9:00
    async def daily_notification(self):
        """毎日の定期通知タスク"""
        try:
            # 設定された時刻に更新
            hour, minute = map(int, self.config.daily_notification_time.split(':'))
            self.daily_notification.change_interval(time=time(hour, minute))
            
            if self.config.notification_channel_id:
                channel = self.get_channel(self.config.notification_channel_id)
                if channel:
                    embed = discord.Embed(
                        title="🌅 おはようございます！",
                        description="今日も一日お疲れ様です。",
                        color=0x00ff00,
                        timestamp=datetime.now()
                    )
                    embed.add_field(
                        name="📅 日付",
                        value=datetime.now().strftime("%Y年%m月%d日"),
                        inline=True
                    )
                    embed.add_field(
                        name="⏰ 時刻",
                        value=datetime.now().strftime("%H:%M"),
                        inline=True
                    )
                    
                    await channel.send(embed=embed)
                    self.logger.info('定期通知を送信しました')
                else:
                    self.logger.warning('通知チャンネルが見つかりません')
            else:
                self.logger.warning('通知チャンネルIDが設定されていません')
                
        except Exception as e:
            self.logger.error(f'定期通知の送信に失敗しました: {e}')
    
    @daily_notification.before_loop
    async def before_daily_notification(self):
        """定期通知タスク開始前の処理"""
        await self.wait_until_ready()
        self.logger.info('定期通知タスクの準備が完了しました')
    
    async def send_notification(
        self, 
        message: str, 
        notification_type: str = "info",
        channel_id: Optional[int] = None
    ) -> bool:
        """
        通知を送信する
        
        Args:
            message: 送信するメッセージ
            notification_type: 通知タイプ（info, warning, error）
            channel_id: 送信先チャンネルID（Noneの場合は設定値を使用）
            
        Returns:
            bool: 送信成功時True
        """
        try:
            target_channel_id = channel_id or self.config.notification_channel_id
            if not target_channel_id:
                self.logger.error('送信先チャンネルが設定されていません')
                return False
            
            channel = self.get_channel(target_channel_id)
            if not channel:
                self.logger.error(f'チャンネルID {target_channel_id} が見つかりません')
                return False
            
            # 通知タイプに応じた色とアイコンを設定
            type_config = {
                "info": {"color": 0x00ff00, "icon": "ℹ️"},
                "warning": {"color": 0xffaa00, "icon": "⚠️"},
                "error": {"color": 0xff0000, "icon": "❌"}
            }
            
            config = type_config.get(notification_type, type_config["info"])
            
            embed = discord.Embed(
                title=f"{config['icon']} {notification_type.upper()}通知",
                description=message,
                color=config["color"],
                timestamp=datetime.now()
            )
            
            await channel.send(embed=embed)
            self.logger.info(f'{notification_type}通知を送信しました: {message}')
            return True
            
        except Exception as e:
            self.logger.error(f'通知の送信に失敗しました: {e}')
            return False


# Botインスタンスの作成
try:
    config = load_config()
    validate_config(config)
    bot = NotificationBot(config)
except Exception as e:
    print(f"設定の読み込みに失敗しました: {e}")
    sys.exit(1)


@bot.tree.command(name="ping", description="Botの応答時間を測定します")
async def ping(interaction: discord.Interaction):
    """Pingコマンド"""
    latency = round(bot.latency * 1000)
    await interaction.response.send_message(f"🏓 Pong! 応答時間: {latency}ms")


@bot.tree.command(name="notification", description="手動で通知を送信します")
@app_commands.describe(
    message="送信するメッセージ",
    notification_type="通知タイプ (info, warning, error)"
)
async def send_notification_command(
    interaction: discord.Interaction,
    message: str,
    notification_type: str = "info"
):
    """手動通知コマンド"""
    # 管理者権限の確認
    if interaction.user.id not in bot.config.admin_user_ids:
        await interaction.response.send_message("❌ このコマンドは管理者のみ使用できます", ephemeral=True)
        return
    
    if notification_type not in ["info", "warning", "error"]:
        await interaction.response.send_message("❌ 通知タイプは info, warning, error のいずれかです", ephemeral=True)
        return
    
    success = await bot.send_notification(message, notification_type)
    
    if success:
        await interaction.response.send_message("✅ 通知を送信しました", ephemeral=True)
    else:
        await interaction.response.send_message("❌ 通知の送信に失敗しました", ephemeral=True)


@bot.tree.command(name="status", description="Botの状態を表示します")
async def status(interaction: discord.Interaction):
    """ステータスコマンド"""
    embed = discord.Embed(
        title="🤖 Bot Status",
        color=0x00ff00,
        timestamp=datetime.now()
    )
    
    embed.add_field(name="🟢 状態", value="オンライン", inline=True)
    embed.add_field(name="⏱️ 応答時間", value=f"{round(bot.latency * 1000)}ms", inline=True)
    embed.add_field(name="📅 起動時間", value=bot.user.created_at.strftime("%Y-%m-%d %H:%M:%S"), inline=True)
    
    if bot.config.notification_channel_id:
        channel = bot.get_channel(bot.config.notification_channel_id)
        channel_name = channel.name if channel else "不明"
        embed.add_field(name="📢 通知チャンネル", value=f"{channel_name} (ID: {bot.config.notification_channel_id})", inline=False)
    
    embed.add_field(name="⏰ 定期通知時刻", value=bot.config.daily_notification_time, inline=True)
    embed.add_field(name="👥 管理者数", value=str(len(bot.config.admin_user_ids)), inline=True)
    
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="set_notification_time", description="定期通知の時刻を変更します")
@app_commands.describe(time_str="時刻 (HH:MM形式)")
async def set_notification_time(interaction: discord.Interaction, time_str: str):
    """通知時刻設定コマンド"""
    # 管理者権限の確認
    if interaction.user.id not in bot.config.admin_user_ids:
        await interaction.response.send_message("❌ このコマンドは管理者のみ使用できます", ephemeral=True)
        return
    
    try:
        # 時刻形式の検証
        hour, minute = map(int, time_str.split(':'))
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            raise ValueError("時刻は00:00-23:59の範囲である必要があります")
        
        # 設定を更新
        bot.config.daily_notification_time = time_str
        bot.daily_notification.change_interval(time=time(hour, minute))
        
        await interaction.response.send_message(f"✅ 定期通知時刻を {time_str} に変更しました", ephemeral=True)
        bot.logger.info(f'定期通知時刻を {time_str} に変更しました (ユーザー: {interaction.user.name})')
        
    except ValueError as e:
        await interaction.response.send_message(f"❌ 無効な時刻形式です: {e}", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ エラーが発生しました: {e}", ephemeral=True)
        bot.logger.error(f'通知時刻設定エラー: {e}')


def main():
    """メイン関数"""
    try:
        bot.logger.info('Discord Botを起動しています...')
        bot.run(bot.config.token)
    except discord.LoginFailure:
        bot.logger.error('Botトークンが無効です')
        sys.exit(1)
    except Exception as e:
        import traceback
        bot.logger.error(f'Botの起動に失敗しました: {e}')
        print(f"詳細なエラー情報: {traceback.format_exc()}")
        sys.exit(1)


if __name__ == "__main__":
    main()
