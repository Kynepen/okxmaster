"""
欧克虾主入口
"""

import json
import signal
import sys
import time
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
        self._init_modules()
        
        # 信号处理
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
            # 使用默认配置
            return self._default_config()
    
    def _default_config(self) -> Dict:
        """默认配置"""
        return {
            'onchain_os': {
                'wallet_address': '',
                'chain_id': 66,
                'rpc_url': 'https://exchainrpc.okex.org'
            },
            'features': {
                'asset_dashboard': {'enabled': True},
                'new_token_monitor': {'enabled': True},
                'gas_predictor': {'enabled': True},
                'smart_money_tracker': {'enabled': True},
                'arbitrage_scanner': {'enabled': True}
            }
        }
    
    def _init_modules(self):
        """初始化模块"""
        # OnchainOS 连接器
        os_config = self.config.get('onchain_os', {})
        self.onchain_os = OnchainOSConnector(os_config)
        
        # 通知器
        notifier_config = self.config.get('telegram', {})
        notifier_config.update(self.config.get('notification', {}))
        self.notifier = Notifier(notifier_config)
        
        # 资产看板
        dashboard_config = self.config.get('features', {}).get('asset_dashboard', {})
        if dashboard_config.get('enabled', True):
            self.asset_dashboard = AssetDashboard(self.onchain_os, dashboard_config)
            logger.info("✅ 资产看板已启用")
        else:
            self.asset_dashboard = None
        
        # 新币监控
        token_config = self.config.get('features', {}).get('new_token_monitor', {})
        if token_config.get('enabled', True):
            self.new_token_monitor = NewTokenMonitor(token_config)
            logger.info("✅ 新币监控器已启用")
        else:
            self.new_token_monitor = None
        
        # Gas预测
        gas_config = self.config.get('features', {}).get('gas_predictor', {})
        if gas_config.get('enabled', True):
            self.gas_predictor = GasPredictor(self.onchain_os, gas_config)
            logger.info("✅ Gas费预测器已启用")
        else:
            self.gas_predictor = None
        
        # 聪明钱追踪
        sm_config = self.config.get('features', {}).get('smart_money_tracker', {})
        if sm_config.get('enabled', True):
            self.smart_money_tracker = SmartMoneyTracker(self.onchain_os, sm_config)
            logger.info("✅ 聪明钱雷达已启用")
        else:
            self.smart_money_tracker = None
        
        # 套利扫描
        arb_config = self.config.get('features', {}).get('arbitrage_scanner', {})
        if arb_config.get('enabled', True):
            self.arbitrage_scanner = ArbitrageScanner(arb_config)
            logger.info("✅ 套利扫描器已启用")
        else:
            self.arbitrage_scanner = None
    
    def _signal_handler(self, signum, frame):
        """信号处理"""
        logger.info("收到停止信号...")
        self.stop()
    
    def run(self):
        """运行欧克虾"""
        self.running = True
        logger.info("🦞 欧克虾启动！发现链上机会，一秒不差！")
        
        # 发送欢迎消息
        self.notifier.send_welcome()
        
        # 主循环
        counter = 0
        while self.running:
            try:
                # 每小时发送资产摘要
                if counter % 3600 == 0 and self.asset_dashboard:
                    summary = self.asset_dashboard.get_assets_summary()
                    self.notifier.send_message(summary)
                
                # 每10分钟检查新币
                if counter % 600 == 0 and self.new_token_monitor:
                    new_tokens = self.new_token_monitor.scan_new_tokens()
                    for token in new_tokens:
                        alert = self.new_token_monitor.get_new_token_alert(token)
                        self.notifier.send_alert("新币上线！", alert)
                
                # 每30分钟检查聪明钱
                if counter % 1800 == 0 and self.smart_money_tracker:
                    transfers = self.smart_money_tracker.scan_transfers()
                    for transfer in transfers:
                        alert = self.smart_money_tracker.get_transfer_alert(transfer)
                        self.notifier.send_alert("聪明钱动向", alert)
                
                counter += 1
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"主循环出错: {e}")
                time.sleep(5)
    
    def stop(self):
        """停止"""
        self.running = False
        logger.info("🦞 欧克虾已停止")
    
    # CLI 命令
    def cmd_assets(self):
        """资产看板"""
        if self.asset_dashboard:
            return self.asset_dashboard.get_assets_summary()
        return "资产看板未启用"
    
    def cmd_gas(self):
        """Gas预测"""
        if self.gas_predictor:
            return self.gas_predictor.get_gas_forecast_report()
        return "Gas预测器未启用"
    
    def cmd_smart(self):
        """聪明钱"""
        if self.smart_money_tracker:
            return self.smart_money_tracker.get_smart_money_summary()
        return "聪明钱雷达未启用"
    
    def cmd_arbitrage(self):
        """套利扫描"""
        if self.arbitrage_scanner:
            return self.arbitrage_scanner.get_arbitrage_report()
        return "套利扫描器未启用"
    
    def cmd_new_tokens(self):
        """新币列表"""
        if self.new_token_monitor:
            return self.new_token_monitor.get_recent_tokens()
        return "新币监控器未启用"
    
    def cmd_help(self):
        """帮助"""
        return """🦞 *欧克虾命令列表*

📊 /assets - 查看多链资产
⛽ /gas - Gas费预测
🐋 /smart - 聪明钱追踪
💱 /arbitrage - 套利扫描
🚀 /new_tokens - 最近新币

💡 提示: 直接发送命令即可"""


def main():
    """主入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='欧克虾 - OKX OnchainOS 智能体')
    parser.add_argument('--config', '-c', default='config/config.json')
    parser.add_argument('--command', '-cmd', help='执行单条命令')
    args = parser.parse_args()
    
    master = OKXMaster(args.config)
    
    if args.command:
        parts = args.command.split()
        cmd = parts[0]
        
        if hasattr(master, f'cmd_{cmd}'):
            method = getattr(master, f'cmd_{cmd}')
            print(method())
        else:
            print(f"未知命令: {cmd}")
            print(master.cmd_help())
    else:
        master.run()


if __name__ == '__main__':
    main()
