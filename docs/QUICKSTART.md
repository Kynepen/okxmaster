# 🦞 欧克虾 (OKX Master) - 快速开始

## 5 分钟上手

### 1. 安装依赖

```bash
git clone https://github.com/kyne1127/okxmaster.git
cd okxmaster
pip install -r requirements.txt
```

### 2. 配置

```bash
cp config/config.example.json config/config.json
# 编辑 config.json 填入你的配置
```

### 3. 运行

```bash
# 正常运行模式
python -m src.main

# 执行单条命令
python -m src.main --command assets
python -m src.main --command gas
python -m src.main --command arbitrage
```

---

## 功能演示

### 查看资产
```bash
$ python -m src.main --command assets

💰 资产看板

📍 钱包地址: 0x1234...5678

⛓️ OKX Chain
💵 余额: 123.456789 OKT
⛽ Gas 价格: 25.50 Gwei
```

### Gas费预测
```bash
$ python -m src.main --command gas

⛽ Gas费预测报告

📊 当前状态
├─ Gas价格: 25.50 Gwei
├─ 转账费用: ~0.000535 OKT
└─ 状态: 🟡 中

📈 趋势预测
📈 1小时后: ~28.50 Gwei
📉 6小时后: ~22.30 Gwei
📉 12小时后: ~20.10 Gwei

💡 操作建议
⏰ Gas 费用正常，可正常操作
```

### 跨链套利扫描
```bash
$ python -m src.main --command arbitrage

💱 跨链套利扫描报告

🎯 发现 2 个套利机会

📌 机会 #1
├─ 代币: ETH
├─ 买入链: OKX ($3456.78)
├─ 卖出链: Ethereum ($3460.12)
├─ 价差: 0.10%
└─ 净利润: $2.34 ✅
```

---

## 命令列表

| 命令 | 功能 |
|------|------|
| `assets` | 资产总览 |
| `assets_detail` | 详细资产报告 |
| `watch_new` | 新币监控 |
| `smart_money` | 聪明钱雷达 |
| `gas` | Gas费预测 |
| `gas_best` | 最佳交易时机 |
| `arbitrage` | 跨链套利扫描 |
| `price_compare` | 链间价格对比 |
| `status` | 系统状态 |
| `help` | 显示帮助 |

---

## 配置说明

### OnchainOS 配置
```json
{
  "onchain_os": {
    "wallet_address": "你的OKX钱包地址",
    "chain_id": 66,
    "rpc_url": "https://exchainrpc.okex.org"
  }
}
```

### Telegram 配置（可选）
```json
{
  "telegram": {
    "bot_token": "你的Bot Token",
    "chat_id": "你的Chat ID"
  }
}
```

---

## 常见问题

**Q: 为什么显示"OnchainOS 连接失败"？**
A: 检查网络连接和 RPC URL 是否正确

**Q: 如何获取 OKX 钱包地址？**
A: 在 OKX App 中点击"钱包"→"接收"→复制地址

**Q: 需要私钥吗？**
A: 不需要！欧克虾使用只读模式，只需要钱包地址

---

🦞 **欧克虾，发现链上机会，一秒不差！**
