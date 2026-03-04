"""
聪明钱雷达 - 追踪大户动向
"""

from typing import Dict, List, Optional
from datetime import datetime
from collections import deque
from loguru import logger

from .onchain_os import OnchainOSConnector


class SmartMoneyTracker:
    """聪明钱追踪器"""
    
    def __init__(self, onchain_os: OnchainOSConnector, config: Dict):
        self.onchain_os = onchain_os
        self.config = config
        self.min_amount = config.get('min_transfer_amount', 10000)  # 最小追踪金额
        self.watched_addresses = set()
        self.transfer_history = deque(maxlen=1000)
        
        # 预设一些聪明钱地址（示例）
        self.smart_whales = [
            # 这里可以添加已知的大户地址
        ]
        
        logger.info(f"🐋 聪明钱雷达初始化完成 | 最小追踪金额: {self.min_amount} OKT")
    
    def add_watch_address(self, address: str) -> bool:
        """添加监控地址"""
        try:
            address = self.onchain_os.w3.to_checksum_address(address)
            self.watched_addresses.add(address)
            logger.info(f"添加监控地址: {address}")
            return True
        except:
            logger.error(f"无效地址: {address}")
            return False
    
    def scan_large_transfers(self, blocks: int = 10) -> List[Dict]:
        """扫描大额转账"""
        large_transfers = []
        
        try:
            latest_block = self.onchain_os.get_block_number()
            
            for block_num in range(latest_block - blocks + 1, latest_block + 1):
                try:
                    block = self.onchain_os.w3.eth.get_block(block_num, full_transactions=True)
                    
                    for tx in block.transactions:
                        if tx.get('value'):
                            value_eth = self.onchain_os.w3.from_wei(tx['value'], 'ether')
                            
                            # 检查是否是大额转账
                            if value_eth >= self.min_amount:
                                transfer = {
                                    'from': tx['from'],
                                    'to': tx['to'],
                                    'value': float(value_eth),
                                    'block_number': tx['blockNumber'],
                                    'tx_hash': tx['hash'].hex(),
                                    'timestamp': datetime.now().isoformat(),
                                    'is_smart_money': tx['from'] in self.watched_addresses or tx['to'] in self.watched_addresses
                                }
                                
                                large_transfers.append(transfer)
                                self.transfer_history.append(transfer)
                
                except Exception as e:
                    continue
        
        except Exception as e:
            logger.error(f"扫描大额转账失败: {e}")
        
        return large_transfers
    
    def get_smart_money_report(self) -> str:
        """获取聪明钱报告"""
        try:
            transfers = self.scan_large_transfers(blocks=5)
            
            if not transfers:
                return "🐋 最近 5 个区块未发现大额转账"
            
            # 分类统计
            smart_transfers = [t for t in transfers if t['is_smart_money']]
            regular_transfers = [t for t in transfers if not t['is_smart_money']]
            
            report = f"""🐋 *聪明钱雷达报告*

📊 统计
├─ 总大额转账: {len(transfers)} 笔
├─ 聪明钱相关: {len(smart_transfers)} 笔
└─ 普通大户: {len(regular_transfers)} 笔

"""
            
            # 聪明钱动态
            if smart_transfers:
                report += "🔥 *聪明钱动向*\n"
                for i, tx in enumerate(smart_transfers[:3], 1):
                    direction = "🟢 买入" if tx['to'] in self.watched_addresses else "🔴 卖出"
                    report += f"""
{i}. {direction}
   ├─ 金额: {tx['value']:.2f} OKT
   ├─ 从: `{tx['from'][:10]}...`
   ├─ 到: `{tx['to'][:10]}...`
   └─ [查看]({self.onchain_os.generate_transaction_link(tx['tx_hash'])})
"""
            
            # 普通大户动态
            if regular_transfers:
                report += "\n💼 *大户动态*\n"
                total_volume = sum(t['value'] for t in regular_transfers)
                report += f"总成交量: {total_volume:.2f} OKT\n"
                report += f"最大单笔: {max(t['value'] for t in regular_transfers):.2f} OKT\n"
            
            # 建议
            report += "\n💡 *操作建议*\n"
            if smart_transfers:
                buys = len([t for t in smart_transfers if t['to'] in self.watched_addresses])
                sells = len([t for t in smart_transfers if t['from'] in self.watched_addresses])
                
                if buys > sells:
                    report += "🟢 聪明钱在买入，市场情绪积极\n"
                elif sells > buys:
                    report += "🔴 聪明钱在卖出，注意风险\n"
                else:
                    report += "🟡 聪明钱操作平衡，保持观察\n"
            else:
                report += "📊 暂无聪明钱动向，关注大户操作\n"
            
            return report
        
        except Exception as e:
            logger.error(f"生成聪明钱报告失败: {e}")
            return "❌ 获取聪明钱报告失败"
    
    def get_watch_list(self) -> str:
        """获取监控列表"""
        if not self.watched_addresses:
            return "📝 暂无监控地址\n使用 /watch_address 0x... 添加"
        
        report = "📝 *监控地址列表*\n\n"
        for i, addr in enumerate(self.watched_addresses, 1):
            report += f"{i}. `{addr}`\n"
        
        return report
