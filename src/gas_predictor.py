"""
Gas费预测器 - 智能节省交易成本
"""

import statistics
from typing import Dict, List
from datetime import datetime, timedelta
from collections import deque
from loguru import logger

from .onchain_os import OnchainOSConnector


class GasPredictor:
    """Gas费预测器"""
    
    def __init__(self, onchain_os: OnchainOSConnector, config: Dict):
        self.onchain_os = onchain_os
        self.config = config
        self.forecast_hours = config.get('forecast_hours', [1, 6, 12])
        self.gas_history = deque(maxlen=1440)  # 保存24小时数据
        logger.info("⛽ Gas费预测器初始化完成")
    
    def record_current_gas(self):
        """记录当前 Gas 价格"""
        try:
            gas_info = self.onchain_os.get_gas_price()
            self.gas_history.append({
                'gwei': gas_info['gwei'],
                'timestamp': datetime.now()
            })
        except Exception as e:
            logger.error(f"记录 Gas 失败: {e}")
    
    def predict_gas(self, hours: int = 1) -> Dict:
        """预测未来 Gas 价格"""
        try:
            if len(self.gas_history) < 10:
                return {
                    'current': self.onchain_os.get_gas_price()['gwei'],
                    'predicted': 0,
                    'confidence': 0,
                    'trend': 'unknown'
                }
            
            # 简单趋势分析
            recent = list(self.gas_history)[-60:]  # 最近1小时
            older = list(self.gas_history)[:-60] if len(self.gas_history) > 60 else list(self.gas_history)
            
            recent_avg = statistics.mean([g['gwei'] for g in recent])
            older_avg = statistics.mean([g['gwei'] for g in older]) if older else recent_avg
            
            # 趋势判断
            if recent_avg > older_avg * 1.1:
                trend = 'up'
                predicted = recent_avg * 1.05
            elif recent_avg < older_avg * 0.9:
                trend = 'down'
                predicted = recent_avg * 0.95
            else:
                trend = 'stable'
                predicted = recent_avg
            
            return {
                'current': recent_avg,
                'predicted': predicted,
                'trend': trend,
                'confidence': min(len(self.gas_history) / 100, 0.9)
            }
        
        except Exception as e:
            logger.error(f"预测 Gas 失败: {e}")
            return {'current': 0, 'predicted': 0, 'trend': 'unknown', 'confidence': 0}
    
    def get_forecast_report(self) -> str:
        """获取预测报告"""
        try:
            current_gas = self.onchain_os.get_gas_price()
            
            report = f"""⛽ *Gas费预测报告*

📊 当前状态
├─ Gas价格: {current_gas['gwei']:.2f} Gwei
├─ 转账费用: ~{(21000 * current_gas['wei']) / 1e18:.6f} OKT
└─ 状态: {'✅ 低' if current_gas['gwei'] < 20 else '🟡 中' if current_gas['gwei'] < 50 else '🔴 高'}

📈 趋势预测
"""
            
            for hours in self.forecast_hours:
                prediction = self.predict_gas(hours)
                trend_emoji = {
                    'up': '📈',
                    'down': '📉',
                    'stable': '➡️',
                    'unknown': '❓'
                }.get(prediction['trend'], '❓')
                
                report += f"{trend_emoji} *{hours}小时后*: ~{prediction['predicted']:.2f} Gwei\n"
            
            # 建议
            report += "\n💡 *操作建议*\n"
            
            if current_gas['gwei'] < 20:
                report += "✅ 当前 Gas 费用较低，建议立即操作\n"
                report += "💰 预计节省: 30-50% 交易成本\n"
            elif current_gas['gwei'] < 50:
                report += "🟡 Gas 费用正常，可正常操作\n"
            else:
                prediction = self.predict_gas(6)
                if prediction['trend'] == 'down':
                    report += "⏰ Gas 费用偏高，建议等待 6 小时后操作\n"
                    report += f"💰 预计可节省: ~{((current_gas['gwei'] - prediction['predicted']) / current_gas['gwei'] * 100):.0f}%\n"
                else:
                    report += "⚠️ Gas 费用持续偏高，非紧急操作建议等待\n"
            
            return report
        
        except Exception as e:
            logger.error(f"生成预测报告失败: {e}")
            return "❌ 获取 Gas 预测失败"
    
    def get_best_time_to_trade(self) -> str:
        """获取最佳交易时间建议"""
        try:
            current = self.onchain_os.get_gas_price()['gwei']
            prediction_6h = self.predict_gas(6)
            prediction_12h = self.predict_gas(12)
            
            best_option = min([
                ('现在', current),
                ('6小时后', prediction_6h['predicted']),
                ('12小时后', prediction_12h['predicted'])
            ], key=lambda x: x[1])
            
            savings = (current - best_option[1]) / current * 100 if current > 0 else 0
            
            if savings > 20:
                return f"⏰ 建议 {best_option[0]} 操作，预计节省 {savings:.0f}% Gas 费"
            else:
                return "✅ 当前是较好的操作时机"
        
        except Exception as e:
            logger.error(f"获取最佳时间失败: {e}")
            return "❌ 无法计算最佳交易时间"
