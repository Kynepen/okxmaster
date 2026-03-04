"""
通知推送模块 - Telegram 集成
"""

import asyncio
from typing import Dict
from loguru import logger


class Notifier:
    """通知推送器"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.bot_token = config.get('bot_token', '')
        self.chat_id = config.get('chat_id', '')
        self.enabled = bool(self.bot_token and self.chat_id)
        logger.info(f"📱 通知推送器初始化: {'启用' if self.enabled else '禁用'}")
    
    async def send_message(self, message: str) -> bool:
        """发送消息"""
        if not self.enabled:
            logger.debug("通知已禁用，跳过发送")
            return False
        
        try:
            import subprocess
            result = subprocess.run(
                [
                    'openclaw', 'message', 'send',
                    '--channel', 'telegram',
                    '--to', self.chat_id.replace('telegram:', ''),
                    '--text', message
                ],
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.returncode == 0
        except Exception as e:
            logger.error(f"发送消息失败: {e}")
            return False
    
    def send_alert(self, title: str, message: str):
        """发送告警"""
        full_message = f"""🔔 *{title}*

{message}"""
        asyncio.create_task(self.send_message(full_message))
    
    def send_welcome(self):
        """发送欢迎消息"""
        welcome = """🦞 *欧克虾上线啦！*

发现链上机会，一秒不差！

📊 我可以帮你：
• 查看多链资产
• 监控新币上线
• 预测 Gas 费用
• 追踪聪明钱
• 发现套利机会

🚀 开始你的链上探索之旅！"""
        
        asyncio.create_task(self.send_message(welcome))
    
    def send_daily_summary(self, summaries: Dict[str, str]):
        """发送每日摘要"""
        message = "📊 *欧克虾每日摘要*\n\n"
        for name, content in summaries.items():
            message += f"{content}\n\n"
        
        asyncio.create_task(self.send_message(message))
