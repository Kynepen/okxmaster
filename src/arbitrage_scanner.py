"""
跨链套利扫描 - 发现价格差异机会
"""

from typing import Dict, List, Optional
from dataclasses import dataclass
from loguru import logger

from .onchain_os import OnchainOSConnector


@dataclass
class PriceInfo:
    """价格信息"""
    chain: str
    price: float
    gas_cost: float  # 跨链Gas成本估算


class ArbitrageScanner:
    """跨链套利扫描器"""
    
    def __init__(self, onchain_os: OnchainOSConnector, config: Dict):
        self.onchain_os = onchain_os
        self.config = config
        self.min_profit = config.get('min_profit_percent', 0.5)  # 最小套利空间%
        
        # 模拟其他链的数据（实际项目需要连接多个RPC）
        self.mock_prices = {
            'OKX': {'ETH': 3456.78, 'USDT': 1.0, 'OKT': 20.5},
            'Ethereum': {'ETH': 3460.12, 'USDT': 1.0, 'OKT': 20.8},
            'Arbitrum': {'ETH': 3455.34, 'USDT': 0.999, 'OKT': 20.3}
        }
        
        logger.info(f"💱 跨链套利扫描器初始化完成 | 最小套利: {self.min_profit}%")
    
    def get_token_price(self, chain: str, token: str) -> float:
        """获取代币价格（模拟）"""
        return self.mock_prices.get(chain, {}).get(token, 0)
    
    def estimate_bridge_cost(self, from_chain: str, to_chain: str) -> float:
        """估算跨链桥成本"""
        # 简化估算，实际项目需要查询具体桥的费用
        base_cost = 5  # 基础跨链费用（美元）
        
        # OKX Chain 跨链成本较低
        if 'OKX' in [from_chain, to_chain]:
            return base_cost * 0.8
        
        return base_cost * 1.2
    
    def scan_arbitrage(self, token: str = 'ETH', amount: float = 1.0) -> List[Dict]:
        """扫描套利机会"""
        opportunities = []
        
        try:
            chains = ['OKX', 'Ethereum', 'Arbitrum']
            
            for buy_chain in chains:
                for sell_chain in chains:
                    if buy_chain == sell_chain:
                        continue
                    
                    buy_price = self.get_token_price(buy_chain, token)
                    sell_price = self.get_token_price(sell_chain, token)
                    
                    if buy_price <= 0 or sell_price <= 0:
                        continue
                    
                    # 计算价差
                    price_diff = sell_price - buy_price
                    profit_percent = (price_diff / buy_price) * 100
                    
                    # 扣除跨链成本
                    bridge_cost = self.estimate_bridge_cost(buy_chain, sell_chain)
                    gross_profit = price_diff * amount
                    net_profit = gross_profit - bridge_cost
                    
                    if profit_percent >= self.min_profit and net_profit > 0:
                        opportunities.append({
                            'token': token,
                            'buy_chain': buy_chain,
                            'sell_chain': sell_chain,
                            'buy_price': buy_price,
                            'sell_price': sell_price,
                            'amount': amount,
                            'gross_profit': gross_profit,
                            'bridge_cost': bridge_cost,
                            'net_profit': net_profit,
                            'profit_percent': profit_percent
                        })
            
            # 按净利润排序
            opportunities.sort(key=lambda x: x['net_profit'], reverse=True)
            
        except Exception as e:
            logger.error(f"扫描套利失败: {e}")
        
        return opportunities
    
    def get_arbitrage_report(self) -> str:
        """获取套利报告"""
        try:
            report = """💱 *跨链套利扫描报告*

"""
            
            # 扫描主流代币
            tokens = ['ETH', 'OKT']
            all_opportunities = []
            
            for token in tokens:
                ops = self.scan_arbitrage(token, amount=1.0)
                all_opportunities.extend(ops)
            
            if not all_opportunities:
                report += "📊 未发现满足条件的套利机会\n"
                report += f"💡 当前最小套利阈值: {self.min_profit}%\n"
                report += "\n*提示: 可以降低阈值查看更多机会*"
                return report
            
            # 显示最佳机会
            report += f"🎯 *发现 {len(all_opportunities)} 个套利机会*\n\n"
            
            for i, op in enumerate(all_opportunities[:3], 1):
                report += f"""
📌 *机会 #{i}*
├─ 代币: {op['token']}
├─ 买入链: {op['buy_chain']} (${op['buy_price']:.2f})
├─ 卖出链: {op['sell_chain']} (${op['sell_price']:.2f})
├─ 价差: {op['profit_percent']:.2f}%
├─ 数量: {op['amount']} {op['token']}
├─ 毛利润: ${op['gross_profit']:.2f}
├─ 跨链成本: ${op['bridge_cost']:.2f}
└─ *净利润: ${op['net_profit']:.2f}* ✅
"""
            
            # 操作建议
            best = all_opportunities[0]
            report += f"\n💡 *操作建议*\n"
            report += f"🎯 最佳机会: {best['buy_chain']} → {best['sell_chain']}\n"
            report += f"💰 预计净收益: ${best['net_profit']:.2f}\n"
            
            if best['net_profit'] > 10:
                report += "🚀 利润空间较大，值得操作\n"
            elif best['net_profit'] > 5:
                report += "✅ 利润空间适中，可以考虑\n"
            else:
                report += "⚠️ 利润空间较小，需权衡成本\n"
            
            # 风险提示
            report += "\n⚠️ *风险提示*\n"
            report += "• 价格波动可能导致套利失败\n"
            report += "• 跨链桥可能存在延迟\n"
            report += "• 请确保有足够资金支付Gas费\n"
            
            return report
        
        except Exception as e:
            logger.error(f"生成套利报告失败: {e}")
            return "❌ 获取套利报告失败"
    
    def get_chain_comparison(self, token: str = 'ETH') -> str:
        """获取链间价格对比"""
        try:
            report = f"""📊 *{token} 价格对比*

"""
            
            chains = ['OKX', 'Ethereum', 'Arbitrum']
            prices = []
            
            for chain in chains:
                price = self.get_token_price(chain, token)
                prices.append((chain, price))
            
            # 找出最低和最高
            min_chain, min_price = min(prices, key=lambda x: x[1])
            max_chain, max_price = max(prices, key=lambda x: x[1])
            
            for chain, price in prices:
                indicator = "🟢 最低" if chain == min_chain else "🔴 最高" if chain == max_chain else "⚪"
                report += f"{chain:12} ${price:,.2f} {indicator}\n"
            
            diff = ((max_price - min_price) / min_price) * 100
            report += f"\n📈 最大价差: {diff:.2f}%\n"
            
            if diff > 1:
                report += f"💡 套利空间: {min_chain} 买入 → {max_chain} 卖出\n"
            
            return report
        
        except Exception as e:
            logger.error(f"生成价格对比失败: {e}")
            return "❌ 获取价格对比失败"
