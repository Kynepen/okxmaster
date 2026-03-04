# 🦞 欧克虾 (OKX Master)

**OKX OnchainOS 原生智能体** - 发现链上机会，一秒不差！

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

---

## ✨ 核心功能

### 📊 多链资产看板
- 一键查看 OKX Chain / Ethereum / Arbitrum 资产
- 实时价格同步
- 资产变动提醒

### 🔔 新币监控器
- 监控 OKX Chain 新合约部署
- 新币上线自动推送
- 早期发现 Alpha 机会

### ⛽ Gas费预测器
- 预测最佳操作时机
- 节省 20-50% 交易成本
- 智能提醒低 Gas 时段

### 🐋 聪明钱雷达
- 追踪大户地址动向
- 大额转账实时预警
- 跟着聪明钱操作

### 💱 跨链套利扫描
- 多链价格对比
- 自动计算套利空间
- Gas费扣除后真实收益

---

## 🚀 快速安装

### 方式 1: 直接克隆
```bash
git clone https://github.com/kyne1127/okxmaster.git
cd okxmaster
pip install -r requirements.txt

cp config/config.example.json config/config.json
# 编辑 config.json 填入配置

python -m src.main
```

### 方式 2: OpenClaw Skill
```bash
cd ~/.openclaw/skills
git clone https://github.com/kyne1127/okxmaster.git
pip install -r okxmaster/requirements.txt
openclaw run okxmaster
```

---

## 🛠️ 技术架构

```
用户 ←→ OpenClaw ←→ 欧克虾 ←→ OnchainOS ←→ OKX Chain
                          ↓
                    智能分析引擎
```

**技术栈:**
- OpenClaw Agent 框架
- OnchainOS SDK
- OKX Chain API
- Python 3.10+

---

## 📝 使用示例

```bash
# 查看多链资产
python -m src.main --command assets

# 监控新币
python -m src.main --command watch_new_tokens

# Gas费预测
python -m src.main --command gas_forecast

# 聪明钱追踪
python -m src.main --command smart_money

# 跨链套利扫描
python -m src.main --command arbitrage
```

---

## 🎨 演示

[演示视频](./docs/demo.mp4) | [截图](./screenshots/)

---

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE)

---

## 🙏 致谢

- [OKX](https://www.okx.com) - OnchainOS
- [OpenClaw](https://github.com/openclaw/openclaw) - AI Agent 框架
- [OKX中文](https://x.com/okxchinese) - 比赛主办方

---

🦞 **欧克虾，发现链上机会，一秒不差！**
