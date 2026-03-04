"""
资产看板 - 多链资产统一管理
"""

from typing import Dict, List
from datetime import datetime
from loguru import logger

from .onchain_os import OnchainOSConnector


class AssetDashboard:
    """多链资产看板"""
    
    def __init__(self, onchain_os: OnchainOSConnector, config: Dict):
        self.onchain_os = onchain_os
        self.config = config
        self.update_interval = config.get('update_interval', 300)
        self.assets_history = []
        logger.info("📊 资产看板初始化完成")
    
    def get_assets_summary(self) -> str:
        """获取资产摘要"""
        try:
            # 获取 OKX Chain 余额
            okc_balance = self.onchain_os.get_balance()
            gas_info = self.onchain_os.get_gas_price()
            
            summary = f"""💰 *资产看板*

📍 钱包地址: `{self.onchain_os.wallet_address[:10]}...{self.onchain_os.wallet_address[-8:]}`

⛓️ *OKX Chain*
💵 余额: {okc_balance:.6f} OKT
⛽ Gas 价格: {gas_info['gwei']:.2f} Gwei

⏰ 更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
            return summary
        except Exception as e:
            logger.error(f"获取资产摘要失败: {e}")
            return "❌ 获取资产信息失败"
    
    def get_detailed_assets(self) -> str:
        """获取详细资产信息"""
        try:
            balance = self.onchain_os.get_balance()
            block_number = self.onchain_os.get_block_number()
            gas_info = self.onchain_os.get_gas_price()
            
            report = f"""📊 *详细资产报告*

👛 钱包信息
├─ 地址: `{self.onchain_os.wallet_address}`
├─ Chain ID: {self.onchain_os.chain_id}
└─ RPC: {self.onchain_os.rpc_url}

💎 资产信息
├─ OKT 余额: {balance:.6f}
├─ 预估美元价值: ${balance * 20:.2f}  (按 $20/OKT)
└─ 区块高度: {block_number:,}

⛽ Gas 信息
├─ 当前 Gas: {gas_info['gwei']:.2f} Gwei
├─ 转账费用: ~{(21000 * gas_info['wei']) / 1e18:.6f} OKT
└─ 状态: {'✅ 正常' if gas_info['gwei'] < 50 else '⚠️ 偏高'}

📈 建议
"""
            # Gas 费建议
            if gas_info['gwei'] < 20:
                report += "💡 Gas 费用较低，适合操作\n"
            elif gas_info['gwei'] < 50:
                report += "💡 Gas 费用正常\n"
            else:
                report += "⚠️ Gas 费用较高，建议等待\n"
            
            return report
        except Exception as e:
            logger.error(f"获取详细资产失败: {e}")
            return "❌ 获取详细资产信息失败"
    
    def check_asset_change(self) -> List[Dict]:
        """检查资产变动"""
        changes = []
        try:
            current_balance = self.onchain_os.get_balance()
            
            if self.assets_history:
                last_record = self.assets_history[-1]
                change = current_balance - last_record['balance']
                
                if abs(change) > 0.001:  # 超过 0.001 OKT
                    changes.append({
                        'type': 'increase' if change > 0 else 'decrease',
                        'amount': abs(change),
                        'timestamp': datetime.now().isoformat()
                    })
            
            # 记录当前余额
            self.assets_history.append({
                'balance': current_balance,
                'timestamp': datetime.now().isoformat()
            })
            
            # 只保留最近100条记录
            if len(self.assets_history) > 100:
                self.assets_history = self.assets_history[-100:]
            
        except Exception as e:
            logger.error(f"检查资产变动失败: {e}")
        
        return changes
