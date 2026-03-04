"""
新币监控器 - 发现早期 Alpha 机会
"""

import time
from typing import Dict, List, Optional
from datetime import datetime
from loguru import logger

from .onchain_os import OnchainOSConnector


class NewTokenMonitor:
    """新币监控器"""
    
    def __init__(self, onchain_os: OnchainOSConnector, config: Dict):
        self.onchain_os = onchain_os
        self.config = config
        self.check_interval = config.get('check_interval', 60)
        self.known_tokens = set()
        self.new_tokens = []
        logger.info("🔍 新币监控器初始化完成")
    
    def scan_new_contracts(self) -> List[Dict]:
        """扫描新合约"""
        new_contracts = []
        
        try:
            # 获取最新区块
            latest_block = self.onchain_os.get_block_number()
            
            # 检查最近 10 个区块
            for block_num in range(latest_block - 9, latest_block + 1):
                try:
                    block = self.onchain_os.w3.eth.get_block(block_num, full_transactions=True)
                    
                    for tx in block.transactions:
                        # 检查合约创建交易
                        if tx.get('to') is None and tx.get('input') and len(tx['input']) > 2:
                            contract_address = self._get_contract_address(tx)
                            if contract_address and contract_address not in self.known_tokens:
                                contract_info = self._analyze_contract(contract_address, tx)
                                if contract_info:
                                    new_contracts.append(contract_info)
                                    self.known_tokens.add(contract_address)
                
                except Exception as e:
                    continue
            
        except Exception as e:
            logger.error(f"扫描新合约失败: {e}")
        
        return new_contracts
    
    def _get_contract_address(self, tx) -> Optional[str]:
        """从交易计算合约地址"""
        try:
            # 使用 nonce 计算合约地址
            from web3 import Web3
            sender = tx['from']
            nonce = tx['nonce']
            
            # 简单实现，实际使用 RLP 编码
            contract_address = Web3.keccak(
                bytes.fromhex(sender[2:].rjust(40, '0')) + nonce.to_bytes(8, 'big')
            ).hex()[-40:]
            
            return f"0x{contract_address}"
        except:
            return None
    
    def _analyze_contract(self, address: str, tx) -> Optional[Dict]:
        """分析合约"""
        try:
            return {
                'address': address,
                'deployer': tx['from'],
                'block_number': tx['blockNumber'],
                'gas_price': self.onchain_os.w3.from_wei(tx['gasPrice'], 'gwei') if tx.get('gasPrice') else 0,
                'timestamp': datetime.now().isoformat(),
                'tx_hash': tx['hash'].hex()
            }
        except:
            return None
    
    def get_new_tokens_report(self) -> str:
        """获取新币报告"""
        new_contracts = self.scan_new_contracts()
        
        if not new_contracts:
            return "🔍 最近 10 个区块未发现新合约"
        
        report = f"""🆕 *发现 {len(new_contracts)} 个新合约*

"""
        for i, contract in enumerate(new_contracts[:5], 1):
            report += f"""
📌 *合约 #{i}*
├─ 地址: `{contract['address'][:10]}...{contract['address'][-8:]}`
├─ 部署者: `{contract['deployer'][:10]}...`
├─ 区块: {contract['block_number']}
├─ Gas: {contract['gas_price']:.2f} Gwei
└─ [查看详情]({self.onchain_os.generate_transaction_link(contract['tx_hash'])})
"""
        
        report += f"\n⚠️ *风险提示: 新合约可能存在风险，请谨慎操作*"
        return report
    
    def monitor_once(self) -> List[Dict]:
        """执行一次监控"""
        return self.scan_new_contracts()
