"""
欧克虾 (OKX Master) 主入口
OKX OnchainOS 原生智能体
"""

import json
import signal
import sys
import time
import argparse
from pathlib import Path
from typing import Dict

from loguru import logger

from .onchain_os import OnchainOSConnector
from .asset_dashboard import AssetDashboard
from .new_token_monitor import NewTokenMonitor
from .gas_predictor import GasPredictor
from .smart_money_tracker import SmartMoneyTracker
from .arbitrage_scanner import ArbitrageScanner
from .notifier import Notifier


class OKXMaster:
    """欧克虾主类"""
    
    def __init__(self, config_path: str = 'config/config.json'):
        self.config = self._load_config(config_path)
        self.running = False
        
        # 初始化各模块
        self._init_modules()
        
        # 设置信号处理
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        logger.info("🦞 欧克虾初始化完成！")
    
    def _load_config(self, config_path: str) -> Dict:
        """加载配置"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"加载配置失败: {e}")
            raise
    
    def _init_modules(self):
        """初始化各模块"""
        # OnchainOS 连接器
        onchain_config = self.config.get('onchain_os', {})
        self.onchain_os = OnchainOSConnector(onchain_config)
        
        # 通知器
        telegram_config = self.config.get('telegram', {})
        self.notifier = Notifier(telegram_config)
        
        # 资产看板
        asset_config = self.config.get('features', {}).get('asset_dashboard', {})
        if asset_config.get('enabled', True):
            self.asset_dashboard = AssetDashboard(self.onchain_os, asset_config)
            logger.info("✅ 资产看板已启用")
        else:
            self.asset_dashboard = None
        
        # 新币监控
        token_config = self.config.get('features', {}).get('new_token_monitor', {})
        if token_config.get('enabled', True):
            self.token_monitor = NewTokenMonitor(self.onchain_os, token_config)
            logger.info("✅ 新币监控已启用")
        else:
            self.token_monitor = None
        
        # Gas预测
        gas_config = self.config.get('features', {}).get('gas_predictor', {})
        if gas_config.get('enabled', True):
            self.gas_predictor = GasPredictor(self.onchain_os, gas_config)
            logger.info("✅ Gas预测已启用")
        else:
            self.gas_predictor = None
        
        # 聪明钱追踪
        smart_config = self.config.get('features', {}).get('smart_money_tracker', {})
        if smart_config.get('enabled', True):
            self.smart_tracker = SmartMoneyTracker(self.onchain_os, smart_config)
            logger.info("✅ 聪明钱追踪已启用")
        else:
            self.smart_tracker = None
        
        # 套利扫描
        arb_config = self.config.get('features', {}).get('arbitrage_scanner', {})
        if arb_config.get('enabled', True):
            self.arb_scanner = ArbitrageScanner(self.onchain_os, arb_config)
            logger.info("✅ 套利扫描已启用")
        else:
            self.arb_scanner = None
    
    def _signal_handler(self, signum, frame):
        """信号处理"""
        logger.info("收到停止信号，正在关闭...")
        self.stop()
    
    def run(self):
        """运行欧克虾"""
        self.running = True
        logger.info("🦞 欧克虾启动！发现链上机会，一秒不差！")
        
        # 发送欢迎消息
        self.notifier.send_welcome()
        
        counter = 0
        while self.running:
            try:
                # 记录Gas价格
                if self.gas_predictor and counter % 60 == 0:
                    self.gas_predictor.record_current_gas()
                
                # 新币监控
                if self.token_monitor and counter % 60 == 0:
                    new_tokens = self.token_monitor.monitor_once()
                    for token in new_tokens:
                        self.notifier.send_new_token_alert(token)
                
                # 聪明钱追踪
                if self.smart_tracker and counter % 120 == 0:
                    transfers = self.smart_tracker.scan_large_transfers()
                    for tx in transfers:
                        if tx['is_smart_money']:
                            self.notifier.send_smart_money_alert(tx)
                
                # 资产变动检查
                if self.asset_dashboard and counter % 300 == 0:
                    changes = self.asset_dashboard.check_asset_change()
                    # TODO: 发送资产变动通知
                
                counter += 1
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"主循环出错: {e}")
                time.sleep(5)
    
    def stop(self):
        """停止欧克虾"""
        self.running = False
        logger.info("🦞 欧克虾已停止")
    
    # ===== CLI 命令接口 =====
    
    def cmd_assets(self):
        """资产总览"""
        if self.asset_dashboard:
            return self.asset_dashboard.get_assets_summary()
        return "资产看板未启用"
    
    def cmd_assets_detail(self):
        """详细资产"""
        if self.asset_dashboard:
            return self.asset_dashboard.get_detailed_assets()
        return "资产看板未启用"
    
    def cmd_watch_new(self):
        """新币监控"""
        if self.token_monitor:
            return self.token_monitor.get_new_tokens_report()
        return "新币监控未启用"
    
    def cmd_smart_money(self):
        """聪明钱"""
        if self.smart_tracker:
            return self.smart_tracker.get_smart_money_report()
        return "聪明钱追踪未启用"
    
    def cmd_gas(self):
        """Gas预测"""
        if self.gas_predictor:
            return self.gas_predictor.get_forecast_report()
        return "Gas预测未启用"
    
    def cmd_gas_best(self):
        """最佳交易时机"""
        if self.gas_predictor:
            return self.gas_predictor.get_best_time_to_trade()
        return "Gas预测未启用"
    
    def cmd_arbitrage(self):
        """套利扫描"""
        if self.arb_scanner:
            return self.arb_scanner.get_arbitrage_report()
        return "套利扫描未启用"
    
    def cmd_price_compare(self):
        """价格对比"""
        if self.arb_scanner:
            return self.arb_scanner.get_chain_comparison()
        return "套利扫描未启用"
    
    def cmd_help(self):
        """帮助"""
        return """🦞 *欧克虾命令列表*

📊 /assets - 资产总览
📊 /assets_detail - 详细资产
🔍 /watch_new - 新币监控
🐋 /smart_money - 聪明钱雷达
⛽ /gas - Gas费预测
⛽ /gas_best - 最佳交易时机
💱 /arbitrage - 跨链套利扫描
📊 /price_compare - 链间价格对比
❓ /help - 显示帮助
"""
    
    def cmd_status(self):
        """状态"""
        return f"""🦞 *欧克虾状态*

⛓️ OnchainOS: {'✅ 已连接' if self.onchain_os.test_connection() else '❌ 未连接'}
📊 资产看板: {'✅' if self.asset_dashboard else '❌'}
🔍 新币监控: {'✅' if self.token_monitor else '❌'}
⛽ Gas预测: {'✅' if self.gas_predictor else '❌'}
🐋 聪明钱追踪: {'✅' if self.smart_tracker else '❌'}
💱 套利扫描: {'✅' if self.arb_scanner else '❌'}
📱 Telegram: {'✅' if self.notifier.enabled else '❌'}

区块高度: {self.onchain_os.get_block_number():,}
"""


def main():
    """主入口"""
    parser = argparse.ArgumentParser(description='欧克虾 - OKX OnchainOS 原生智能体')
    parser.add_argument('--config', '-c', default='config/config.json', help='配置文件路径')
    parser.add_argument('--command', '-cmd', help='执行单条命令')
    args = parser.parse_args()
    
    # 创建欧克虾实例
    master = OKXMaster(args.config)
    
    if args.command:
        # 执行单条命令
        cmd_name = f"cmd_{args.command}"
        if hasattr(master, cmd_name):
            method = getattr(master, cmd_name)
            result = method()
            print(result)
        else:
            print(f"未知命令: {args.command}")
            print(master.cmd_help())
    else:
        # 正常运行模式
        master.run()


if __name__ == '__main__':
    main()
