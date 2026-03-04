"""
Gas费预测器 - 智能节省交易成本
"""

from typing import Dict, List
from datetime import datetime, timedelta
from statistics import mean
from loguru import logger

from .onchain_os import OnchainOSConnector


class GasPredictor:
    """Gas费预测器"""
    
    def __init__(self, onchain_os: OnchainOSConnector, config: Dict):
        self.os = onchain_os
        self.config = config
        self.forecast_hours = config.get('forecast_hours', [1, 6, 12])
        self.price_history = []
        logger.info("⛽ Gas费预测器初始化完成")
    
    def record_gas_price(self):
        """记录当前 Gas 价格"""
        try:
            gas_price = self.os.get_gas_price()
            self.price_history.append({
                'gwei': gas_price['gwei'],
                'timestamp': datetime.now().isoformat()
            })
            
            # 只保留最近 24 小时的数据
            cutoff = datetime.now() - timedelta(hours=24)
            self.price_history = [
                p for p in self.price_history 
                if datetime.fromisoformat(p['timestamp']) > cutoff
            ]
        except Exception as e:
            logger.error(f"记录 Gas 价格失败: {e}")
    
    def predict_gas_price(self, hours: int = 1) -> Dict:
        """预测未来 Gas 价格"""
        if len(self.price_history) < 10:
            return {
                'current': self.os.get_gas_price()['gwei'],
                'predicted': self.os.get_gas_price()['gwei'],
                'confidence': 0.0,
                'trend': 'unknown'
            }
        
        # 简单趋势分析
        prices = [p['gwei'] for p in self.price_history[-20:]]
        current_price = prices[-1]
        avg_price = mean(prices)
        
        # 判断趋势
        if current_price < avg_price * 0.9:
            trend = 'low'
            predicted = current_price * 0.95
        elif current_price > avg_price * 1.1:
            trend = 'high'
            predicted = current_price * 1.05
        else:
            trend = 'normal'
            predicted = avg_price
        
        return {
            'current': current_price,
            'predicted': predicted,
            'avg_24h': avg_price,
            'trend': trend,
            'confidence': min(len(self.price_history) / 100, 1.0)
        }
    
    def get_gas_forecast_report(self) -> str:
        """获取 Gas 预测报告"""
        self.record_gas_price()
        
        current = self.os.get_gas_price()
        
        report = f"""⛽ *Gas费预测报告*

📊 *当前费用*
当前 Gas: {current['gwei']:.2f} Gwei
预估转账: {current['gwei'] * 21000 / 1e9:.8f} OKT

🔮 *趋势预测*"""
        
        for hours in self.forecast_hours:
            prediction = self.predict_gas_price(hours)
            trend_emoji = {
                'low': '🟢',
                'normal': '🟡',
                'high': '🔴',
                'unknown': '⚪'
            }.get(prediction['trend'], '⚪')
            
            report += f"\n{trend_emoji} {hours}小时后: {prediction['predicted']:.2f} Gwei"
        
        # 最佳时机建议
        prediction_1h = self.predict_gas_price(1)
        if prediction_1h['trend'] == 'low':
            report += "\n\n💡 *建议*: 当前是不错的交易时机！"
        elif prediction_1h['trend'] == 'high':
            report += "\n\n💡 *建议*: 建议等待 Gas 费下降后再交易"
        
        return report
    
    def calculate_savings(self, gas_limit: int = 21000) -> Dict:
        """计算潜在节省"""
        if len(self.price_history) < 10:
            return {'potential_savings': 0, 'percent': 0}
        
        prices = [p['gwei'] for p in self.price_history]
        current = prices[-1]
        min_price = min(prices)
        
        current_cost = current * gas_limit / 1e9
        min_cost = min_price * gas_limit / 1e9
        
        return {
            'current_cost': current_cost,
            'best_cost': min_cost,
            'potential_savings': current_cost - min_cost,
            'percent': ((current_cost - min_cost) / current_cost * 100) if current_cost > 0 else 0
        }
