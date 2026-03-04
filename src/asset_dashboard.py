"""
资产看板 - 多链资产管理
"""

from typing import Dict, List
from datetime import datetime
from loguru import logger

from .onchain_os import OnchainOSConnector


class AssetDashboard:
    """多链资产看板"""
    
    def __init__(self, onchain_os: OnchainOSConnector, config: Dict):
        self.os = onchain_os
        self.config = config
        self.update_interval = config.get('update_interval', 300)
        self.assets_history = []
        logger.info("📊 资产看板初始化完成")
    
    def get_assets_summary(self) -> str:
        """获取资产摘要"""
        try:
            # 获取 OKX Chain 资产
            okx_balance = self.os.get_balance()
            gas_price = self.os.get_gas_price()
            
            summary = f"""💰 *资产看板*

📍 钱包地址: `{self.os.wallet_address[:10]}...{self.os.wallet_address[-8:]}`
⛓️ 当前网络: OKX Chain (Chain ID: {self.os.chain_id})

💎 *资产明细*
OKT (原生代币): {okx_balance:.6f} OKT
💵 预估价值: \${okx_balance * 50:.2f} USD

⛽ *Gas 费用*
当前 Gas: {gas_price['gwei']:.2f} Gwei
预估转账费用: {gas_price['gwei'] * 21000 / 1e9:.8f} OKT

🔄 *数据更新*: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*"""
            
            return summary
        except Exception as e:
            logger.error(f"获取资产摘要失败: {e}")
            return "❌ 获取资产数据失败"
    
    def get_detailed_assets(self) -> Dict:
        """获取详细资产列表"""
        assets = {
            'okx_chain': {
                'okt': self.os.get_balance(),
                'gas_price': self.os.get_gas_price()['gwei']
            },
            'timestamp': datetime.now().isoformat()
        }
        return assets
    
    def check_asset_change(self) -> List[Dict]:
        """检查资产变动"""
        changes = []
        
        current_balance = self.os.get_balance()
        
        if self.assets_history:
            last_record = self.assets_history[-1]
            balance_diff = current_balance - last_record['balance']
            
            if abs(balance_diff) > 0.001:  # 变动超过 0.001 OKT
                changes.append({
                    'token': 'OKT',
                    'change': balance_diff,
                    'current': current_balance,
                    'timestamp': datetime.now().isoformat()
                })
        
        # 记录当前状态
        self.assets_history.append({
            'balance': current_balance,
            'timestamp': datetime.now().isoformat()
        })
        
        # 只保留最近 100 条记录
        if len(self.assets_history) > 100:
            self.assets_history = self.assets_history[-100:]
        
        return changes
