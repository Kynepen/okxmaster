"""
通知推送模块 - Telegram 集成
"""

import asyncio
from typing import Optional, Dict
from datetime import datetime, time as dt_time
from loguru import logger


class Notifier:
    """通知推送器"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.bot_token = config.get('bot_token', '')
        self.chat_id = config.get('chat_id', '')
        self.enabled = bool(self.bot_token and self.chat_id)
        
        if self.enabled:
            logger.info("✅ 通知推送器初始化完成")
        else:
            logger.warning("⚠️ Telegram 未配置，通知功能已禁用")
    
    async def send_message(self, message: str) -> bool:
        """发送消息"""
        if not self.enabled:
            logger.debug("通知已禁用")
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
    
    def send_sync(self, message: str):
        """同步发送消息"""
        try:
            asyncio.create_task(self.send_message(message))
        except:
            pass
    
    def send_welcome(self):
        """发送欢迎消息"""
        welcome = """🦞 *欧克虾上线啦！*

发现链上机会，一秒不差！

📊 我可以帮你：
• 查看多链资产
• 监控新币上线
• 预测最佳Gas时机
• 追踪聪明钱动向
• 发现跨链套利机会

💡 使用说明：
发送 /help 查看所有命令

🚀 开始你的链上智能之旅！"""
        
        self.send_sync(welcome)
    
    def send_help(self):
        """发送帮助信息"""
        help_text = """🦞 *欧克虾命令列表*

📊 *资产命令*
/assets - 资产总览
/assets_detail - 详细资产报告

🔍 *监控命令*
/watch_new - 新币监控
/smart_money - 聪明钱雷达

⛽ *Gas命令*
/gas - Gas费预测
/gas_best - 最佳交易时机

💱 *套利命令*
/arbitrage - 跨链套利扫描
/price_compare - 链间价格对比

📊 *其他命令*
/help - 显示帮助
/status - 系统状态

💡 提示: 所有命令支持 Telegram 直接点击
"""
        self.send_sync(help_text)
    
    def send_new_token_alert(self, token_info: Dict):
        """发送新币提醒"""
        message = f"""🆕 *发现新合约！*

📌 地址: `{token_info['address'][:10]}...{token_info['address'][-8:]}`
👤 部署者: `{token_info['deployer'][:10]}...`
⛽ Gas: {token_info['gas_price']:.2f} Gwei

[查看交易](https://www.oklink.com/okexchain/tx/{token_info['tx_hash']})

⚠️ 新合约风险较高，请谨慎操作"""
        
        self.send_sync(message)
    
    def send_smart_money_alert(self, transfer: Dict):
        """发送聪明钱提醒"""
        direction = "买入" if transfer['is_smart_money'] else "大额转账"
        emoji = "🟢" if direction == "买入" else "💰"
        
        message = f"""{emoji} *聪明钱动向*

{direction}: {transfer['value']:.2f} OKT
From: `{transfer['from'][:10]}...`
To: `{transfer['to'][:10]}...`

[查看详情](https://www.oklink.com/okexchain/tx/{transfer['tx_hash']})"""
        
        self.send_sync(message)
    
    def send_gas_alert(self, current_gas: float, predicted_gas: float):
        """发送 Gas 提醒"""
        if current_gas < 20:
            message = f"""⛽ *Gas费提醒*

✅ 当前 Gas: {current_gas:.2f} Gwei
💰 转账费用: ~{(21000 * current_gas) / 1e9:.6f} OKT

💡 现在是操作的好时机！"""
            self.send_sync(message)
