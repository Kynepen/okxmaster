"""
OnchainOS 连接器 - 原生钱包集成
"""

import json
from typing import Dict, Optional, List
from web3 import Web3
from loguru import logger


class OnchainOSConnector:
    """OnchainOS 连接器 - 实现深度集成"""
    
    def __init__(self, config: Dict):
        self.wallet_address = config.get('wallet_address', '')
        self.chain_id = config.get('chain_id', 66)  # OKX Chain mainnet
        self.rpc_url = config.get('rpc_url', 'https://exchainrpc.okex.org')
        
        # 初始化 Web3
        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        
        if self.w3.is_connected():
            logger.info(f"✅ OnchainOS 连接成功 | Chain ID: {self.chain_id}")
        else:
            logger.error("❌ OnchainOS 连接失败")
    
    def get_balance(self, token_address: Optional[str] = None) -> float:
        """获取钱包余额"""
        try:
            if token_address and token_address != 'native':
                # ERC20 代币余额
                abi = '[{"constant":true,"inputs":[{"name":"_owner","type":"address"}],"name":"balanceOf","outputs":[{"name":"balance","type":"uint256"}],"type":"function"}]'
                contract = self.w3.eth.contract(address=token_address, abi=json.loads(abi))
                balance = contract.functions.balanceOf(self.wallet_address).call()
                decimals = 18  # 简化处理
                return balance / (10 ** decimals)
            else:
                # 原生代币余额
                balance = self.w3.eth.get_balance(self.wallet_address)
                return self.w3.from_wei(balance, 'ether')
        except Exception as e:
            logger.error(f"获取余额失败: {e}")
            return 0.0
    
    def get_gas_price(self) -> Dict:
        """获取当前 Gas 价格"""
        try:
            gas_price = self.w3.eth.gas_price
            return {
                'wei': gas_price,
                'gwei': self.w3.from_wei(gas_price, 'gwei'),
                'ether': self.w3.from_wei(gas_price, 'ether')
            }
        except Exception as e:
            logger.error(f"获取 Gas 价格失败: {e}")
            return {'wei': 0, 'gwei': 0, 'ether': 0}
    
    def get_transaction_count(self) -> int:
        """获取交易 nonce"""
        try:
            return self.w3.eth.get_transaction_count(self.wallet_address)
        except Exception as e:
            logger.error(f"获取交易计数失败: {e}")
            return 0
    
    def estimate_gas(self, to: str, value: float) -> int:
        """估算 Gas 费用"""
        try:
            tx = {
                'to': to,
                'from': self.wallet_address,
                'value': self.w3.to_wei(value, 'ether')
            }
            return self.w3.eth.estimate_gas(tx)
        except Exception as e:
            logger.error(f"估算 Gas 失败: {e}")
            return 21000  # 默认转账 Gas
    
    def get_block_number(self) -> int:
        """获取最新区块高度"""
        try:
            return self.w3.eth.block_number
        except Exception as e:
            logger.error(f"获取区块高度失败: {e}")
            return 0
    
    def get_transaction_receipt(self, tx_hash: str) -> Optional[Dict]:
        """获取交易回执"""
        try:
            receipt = self.w3.eth.get_transaction_receipt(tx_hash)
            return {
                'status': receipt.status,
                'gas_used': receipt.gasUsed,
                'block_number': receipt.blockNumber,
                'effective_gas_price': receipt.effectiveGasPrice if hasattr(receipt, 'effectiveGasPrice') else 0
            }
        except Exception as e:
            logger.error(f"获取交易回执失败: {e}")
            return None
    
    def test_connection(self) -> bool:
        """测试连接"""
        return self.w3.is_connected()
    
    def generate_transaction_link(self, tx_hash: str) -> str:
        """生成交易链接"""
        base_url = "https://www.oklink.com/okexchain"
        return f"{base_url}/tx/{tx_hash}"
    
    def generate_address_link(self, address: str) -> str:
        """生成地址链接"""
        base_url = "https://www.oklink.com/okexchain"
        return f"{base_url}/address/{address}"
