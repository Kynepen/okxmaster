"""
聪明钱雷达 - 追踪大户动向
"""

from typing import Dict, List, Set
from datetime import datetime
from loguru import logger

from .onchain_os import OnchainOSConnector


class SmartMoneyTracker:
    """聪明钱雷达"""
    
    def __init__(self, onchain_os: OnchainOSConnector, config: Dict):
        self.os = onchain_os
        self.config = config
        self.min_amount = config.get('min_transfer_amount', 10000)  # 最低追踪金额
        
        # 已知的聪明钱地址 (示例)
        self.smart_wallets = [
            '0x1111111111111111111111111111111111111111',
            '0x2222222222222222222222222222222222222222',
        ]
        
        self.known_transactions = set()
        logger.info("🐋 聪明钱雷达初始化完成")
    
    def add_smart_wallet(self, address: str, label: str = ''):
        """添加聪明钱地址"""
        if address not in self.smart_wallets:
            self.smart_wallets.append(address)
            logger.info(f"添加聪明钱地址: {label or address}")
    
    def scan_transfers(self) -> List[Dict]:
        """扫描大额转账"""
        # 实际应用中从链上获取真实数据
        # 这里使用模拟数据展示功能
        
        mock_transfers = [
            {
                'from': '0x1111111111111111111111111111111111111111',
                'to': '0xabcdef1234567890abcdef1234567890abcdef12',
                'amount': 50000,
                'token': 'OKT',
                'tx_hash': '0xabc123def456',
                'timestamp': datetime.now().isoformat()
            }
        ]
        
        significant_transfers = []
        for transfer in mock_transfers:
            if transfer['amount'] >= self.min_amount:
                tx_key = f"{transfer['tx_hash']}"
                if tx_key not in self.known_transactions:
                    self.known_transactions.add(tx_key)
                    significant_transfers.append(transfer)
        
        return significant_transfers
    
    def get_transfer_alert(self, transfer: Dict) -> str:
        """生成转账提醒"""
        is_smart = transfer['from'] in self.smart_wallets
        
        alert = f"""🐋 *聪明钱动向*

{'🔥' if is_smart else '💸'} 大额转账检测

💰 金额: {transfer['amount']:,.2f} {transfer['token']}
📤 转出: `{transfer['from'][:10]}...{transfer['from'][-8:]}`
📥 转入: `{transfer['to'][:10]}...{transfer['to'][-8:]}`
⏰ 时间: {transfer['timestamp']}

{'👀 这是已标记的聪明钱地址！' if is_smart else '⚠️ 注意: 大额资金流动'}"""
        
        return alert
    
    def get_smart_money_summary(self) -> str:
        """获取聪明钱摘要"""
        return f"""🐋 *聪明钱雷达*

📊 监控状态
已追踪地址: {len(self.smart_wallets)} 个
最低追踪金额: {self.min_amount:,.0f} OKT

📈 最近活动
监控中... 大额转账将实时推送

💡 *提示*: 当聪明钱有大额操作时，会立即通知你！"""
