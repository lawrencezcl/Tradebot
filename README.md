# GROK QUANT (v5.3 Obsidian Pro-Terminal & AI Quant Analyst)

> **纯 MT5 MCP 驱动的 10 模块闭环 AI 量化交易终端 · Hyperliquid/Axiom 级极简暗黑三栏设计 · AI 短中线智能分析与实盘持仓深度诊断 · 5/15/30 秒逐笔精度**
>
> *A 100% MetaTrader 5 MCP-powered, 10-module closed-loop institutional trading terminal featuring an above-the-fold Obsidian 3-column cockpit, multi-horizon AI technical & live position advisor (`M5 / H1`), interactive SVG Trading Block Studio, sub-minute tick-bar synthesis (`S5/S15/S30`), and Walk-Forward tuned multi-alpha strategies (`XAUUSDz / USTECz / BTCUSDz`).*

---

## 核心特性 Highlights

- **100% 纯 MT5 MCP 实盘数据源与执行**（已彻底移除模拟盘）：直连本地 MetaTrader 5 MCP 服务，自动同步终端已打开图表（`list_open_charts`）、精确持仓单号（`position_id`）及挂载的自定义指标缓冲区（`SuperTrend` / `筹码峰 ChipPeak`），默认以 **`MONITOR`（只读安全监控）** 启动，需二次弹窗确认 + MT5 工具栏算法交易开关开启后才会下发真实订单。
- **Obsidian 极简专业五视图终端（v5.3）**：
  - **`交易终端 (Terminal)`**：首屏 `100vh` 无滚动三栏专业布局——左栏 MT5 监控品种列表（置顶调优三品种）、中央全高 TradingView K 线与筹码分布 + 底部停靠栏（实盘持仓 / AI 决策逻辑 / 执行日志 / 历史成交）、右栏实盘策略计划票面与小账户复利引擎。
  - **`AI 分析 (AI Analyst)`**：短线（`M5`）与中线（`H1`）多周期形态识别（TA-Lib K 线形态、`BOS/CHoCH`、双顶/双底、流动性扫损、`FVG` 失衡缺口、`TTM Squeeze`）、全维度 7 组指标对比矩阵、校准多空概率条、双周期可执行交易计划，以及 **现有 MT5 实盘持仓逐笔健康度审计（裸奔无止损预警、单 ATR 敞口、建议 SL/TP 一键写入 MT5）**。
  - **`策略节点 (Blocks)`**：独立全屏点阵蓝图 SVG Trading Block Studio，支持实时启停多周期共振、新闻波动盾与反马丁复利节点。
  - **`策略排行 (Arena)`**：`nof1.ai` 风格 6 大策略引擎实时胜率/OOS/PF 竞技场 + 三大主力专项调优参数包一键应用。
  - **`深度矩阵 (Matrix)`**：6×6 实盘胜负矩阵、相关性雷达、六路群体 3D 环面、500ms 流动性深度、优势振荡器与 100 路径蒙特卡洛退出模拟。
  - **完整中英双语切换**（`中文 / EN`）。
- **5s / 15s / 30s 毫秒逐笔精度 + 6 家族高胜率指标体系**：
  - 毫秒级 Tick 增量去重合成 `S5 / S15 / S30` K 线及微结构字段（`OFI`、`CVD`、`Tick VWAP`、`Tick Intensity`、`Spread bps`）。
  - 内置 1D 自适应 **Kalman Filter**、**Connors RSI(2/3)**、**KAMA / KER**、**Choppiness Index**、**ATR SuperTrend**、**TTM Squeeze** 与 6 家族 Walk-Forward（60% 样本内 / 40% 样本外）进化实验室。
- **小账户（\$500–\$1,000）科学复利与铁血风控**：
  - **反马丁连胜推进（Anti-Martingale House Money Press）**：亏损绝不加仓；回撤 `>= 1.8%` 自动防御降档 `0.5x`，回撤 `>= 3.0%` 自动熔断；仅在真实连胜时阶梯放大仓位乘数（`1.00x → 1.15x → 1.30x → 1.45x`，硬上限 `2.5%`）并设 **日盈利锁舱目标（`+4%`）**。
  - **分品种两段式保本追踪**：盈利达 `+0.85R/+1.0R` 自动移损至保本位，达 `+1.15R/+1.35R` 开启 `ATR` 追踪止损并动态上移止盈天花板。
  - **独立确定性风控护卫（`DeterministicRiskGuard`）**：AI 绝不拥有无限制下单权限，所有信号必须通过评分、优势、点差、`TP >= 3× 往返成本`、冷却时间、最大持仓数、1/4 凯利手数与最小手风险上限（`<= 4%` 净值）的硬性程序拦截。

---

## 系统闭环架构 Architecture

```mermaid
flowchart LR
    A["01 · MT5 MCP 逐笔引擎<br/>TickBarEngine (S5/S15/S30/M1/M5/H1)"] --> B["02 · 多周期共振 & 时段<br/>HTF/M5/LTF · ICT Killzone"]
    B --> C["03 · 高胜率策略核<br/>TA-Lib · Kalman · SuperTrend · OFI<br/>VectorBT 6-Alpha Walk-Forward"]
    C --> D["04 · 新闻波动 & 成本盾<br/>ATR Shock · Rollover · TP>=3x Cost"]
    D --> E["05 · 反马丁复利 & 组合优化<br/>skfolio · 1/4 Kelly · +1R BE · ATR Trail"]
    E --> F["06 · MT5 实盘直连路由<br/>DeterministicRiskGuard<br/>MONITOR / LIVE"]
    F --> G["DuckDB 持久化存储<br/>QuantStats 绩效复盘<br/>TradingView War-Room UI"]
    G -.->|APScheduler 闭环调度| A
```

更多底层设计细节请查阅：[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

---

## 10 大开源核心模块清单

| # | 模块 | 项目 | 在本系统中的职责 | 源码路径 |
|---|---|---|---|---|
| 01 | **TradingView Lightweight Charts** | `lightweight-charts v4.2.3` | 专业量化 K 线面板，叠加 Kalman / VWAP / KAMA / MT5 SuperTrend / 筹码峰与成交量分布 | `tradebot/web/vendor/lightweight-charts.js`, `tradebot/web/app.js` |
| 02 | **APScheduler** | `apscheduler` | 4 路异步定时调度：1s 逐笔刷新与保本追踪、5s 群体信号扫描、15s MT5 账户同步、300s 回测与组合优化 | `tradebot/scheduler/orchestrator.py` |
| 03 | **DuckDB** | `duckdb` | 线程安全嵌入式分析库（7 张表），持久化市场快照、逐笔流、群体信号、真实成交、回测与净值历史 | `tradebot/storage/duckdb_store.py` |
| 04 | **QuantStats** | `quantstats` | 自动计算 Sharpe / Sortino / Calmar / 最大回撤 / 胜率，生成内嵌 HTML 量化绩效报告 | `tradebot/analytics/quantstats_reporter.py` |
| 05 | **skfolio** | `skfolio` | 风险预算（`RiskBudgeting`）与均值风险（`MeanRisk`）跨品种动态资金权重优化 | `tradebot/portfolio/skfolio_optimizer.py` |
| 06 | **TA-Lib** | `TA-Lib` | 核心技术指标 + 1D Kalman Filter、Connors RSI(2/3)、KAMA/KER、CHOP、SuperTrend、TTM Squeeze、OFI/CVD | `tradebot/indicators/talib_engine.py` |
| 07 | **VectorBT** | `vectorbt` | 6 大家族 Walk-Forward（60% IS / 40% OOS）高频网格回测与冠军策略进化引擎 | `tradebot/backtest/vectorbt_engine.py` |
| 08 | **Freqtrade** | `freqtrade` | 标准化 `IStrategy` 策略封装（`GrokSwarmStrategy`）+ 6 路群体智能体协同投票 + 蒙特卡洛退出模拟 | `tradebot/strategies/grok_swarm_strategy.py`, `user_data/` |
| 09 | **CCXT** | `ccxt` | 统一交易所抽象适配层（已按需默认锁定 100% MT5 MCP 数据源，可扩展多所联动） | `tradebot/feeds/realtime_stream.py` |
| 10 | **Cryptofeed** | `cryptofeed` | 毫秒级逐笔流与 500ms 盘口深度桶（Watch River & Trade Tape）实时引擎 | `tradebot/feeds/tick_bars.py`, `tradebot/feeds/realtime_stream.py` |

---

## 三大主力品种 Walk-Forward 专项调优结果

基于真实 Exness MT5 历史数据（1800 根 `M5` + 1600 根 `M1`，含 `3.2 bps` 往返手续费与滑点缓冲）严格按 **60% 样本内 / 40% 样本外** 寻优，并固化于 `tradebot/strategies/symbol_profiles.py`：

| 品种 | 周期 | 传统基线 `EMA+RSI` OOS 胜率 | 调优冠军策略 | 样本外 (OOS) 胜率 | 样本外盈亏比 (PF) | 样本外最大回撤 | 专属风控参数 |
|---|---|---:|---|---:|---:|---:|---|
| **XAUUSDz** (黄金) | `M5` | `25.0%` | `Kalman_RSI2_MeanRev` | **`71.4%`** | **`2.27`** | `0.43%` | `KalQ=5e-5, Z=1.60, SL 1.5/TP 2.4 ATR, BE +0.85R, Trail 1.25 ATR` |
| **USTECz** (纳指) | `M5` | `13.1%` | `Kalman_RSI2_MeanRev` | **`75.0%`** | **`9.99`** | `0.06%` | `KalQ=1e-4, Z=1.85, CHOP>50, ST=3.2, SL 1.8/TP 2.6 ATR, BE +1.0R` |
| **BTCUSDz** (比特币) | `M5` | `25.0%` | `SuperTrend_KAMA_Pullback` | **`87.5%`** | **`4.79`** | `0.88%` | `ST=2.8, RSI3<36, KER>=0.20, SL 1.6/TP 2.8 ATR, Trail 1.65 ATR, 24/7` |

完整微观结构分析与 `M1/秒级` 调优表请见：[docs/STRATEGY_TUNING.md](docs/STRATEGY_TUNING.md)

---

## 快速开始 Quick Start

### 1. 环境准备（Python 3.12 + `uv`）

```bash
git clone https://github.com/lawrencezcl/Tradebot.git
cd Tradebot

# 使用 uv 创建 Python 3.12 虚拟环境并安装全部依赖
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e .
```

### 2. 配置本地 MT5 MCP 凭证（切勿提交真实 Token）

复制配置模板并填入你本地 MetaTrader 5 MCP 服务端的 Bearer Token：

```bash
cp .mcp.json.example .mcp.json
cp .codex/config.toml.example .codex/config.toml
```

编辑 `.mcp.json`（Claude Code / 本项目读取）或 `.codex/config.toml`（Codex 读取），或通过环境变量注入：

```bash
export MT5_MCP_TOKEN="your_local_mt5_mcp_bearer_token"
export MT5_TERMINAL_MCP_URL="http://127.0.0.1:22346/mcp"
export MT5_METAEDITOR_MCP_URL="http://127.0.0.1:22345/mcp"
```

> **注意**：请确保本地 MetaTrader 5 终端与 MCP 桥接服务已启动在 `127.0.0.1:22346`。系统已自动配置 `NO_PROXY=127.0.0.1,localhost` 防止本地代理导致 `502`。

### 3. 启动量化战情终端

```bash
./run.sh
```

启动后在浏览器访问：**http://127.0.0.1:8787/**

### 4. 运行自动化测试

```bash
NO_PROXY=127.0.0.1,localhost .venv/bin/pytest -v tests/test_pipeline.py
```

---

## 核心 API 接口一览

| 方法 | 路径 | 说明 |
|---|---|---|
| `GET` | `/api/state` | 获取全量实时仪表盘状态（账户、Trading Blocks、狙击卡片、Alpha Arena、复利遥测等） |
| `WS` | `/ws/live` | WebSocket 实时状态推送通道 |
| `GET` | `/api/symbols` | 获取 MT5 已打开图表、Market Watch 与经纪商全量品种目录 |
| `POST` | `/api/symbols/select` | 批量更新监控品种并触发回测与权重重算 |
| `POST` | `/api/symbols/focus` | 切换主图表焦点品种与周期 |
| `POST` | `/api/symbols/sync-open-charts` | 一键同步 MT5 当前打开的所有图表（支持 `ALL` / `M5` / `H1`） |
| `POST` | `/api/precision` | 切换实时精度（`S5` / `S15` / `S30` / `M1` / `M5` / `H1` / `AUTO`） |
| `GET` | `/api/candles/{symbol}` | 获取指定品种 K 线、Kalman/VWAP/KAMA、MT5 SuperTrend/筹码峰与成交量分布 |
| `GET` | `/api/alpha/explore` | 实时运行 6 策略家族 Walk-Forward 胜率竞技场探索 |
| `POST` | `/api/alpha/pin` | 锁定指定策略家族或切回 `AUTO` 自动冠军模式 |
| `GET` | `/api/tuning/profiles` | 获取三大主力品种专项调优参数包 |
| `POST` | `/api/tuning/apply/{symbol}` | 一键聚焦并应用 `XAUUSDz` / `USTECz` / `BTCUSDz` 专项调优配置 |
| `POST` | `/api/blocks/toggle` | 实时启停可视化 Trading Block 节点（`mtf_gate` / `news_shield` / `anti_martingale` / `partial_tp_be`） |
| `POST` | `/api/control/profile` | 切换小账户复利档位（`MONK` / `SNIPER` / `TURBO`） |
| `POST` | `/api/control/mode` | 切换 `monitor`（只读监控）与 `live`（需 `confirm_live=true` 且通过回测门禁） |
| `POST` | `/api/control/kill-switch` | 紧急停止开关（立即撤防并可选平掉全部 MT5 实盘持仓） |
| `POST` | `/api/trade/sniper-execute` | 一键风控实盘狙击开仓（严格校验 `live` 武装、MT5 算法交易开关与确定性风控护卫） |
| `POST` | `/api/trade/close-mt5/{ticket}` | 通过 MT5 MCP 平掉指定单号的实盘持仓 |
| `GET` | `/api/ai/analysis` | 获取指定品种短中线（`M5/H1`）AI 形态/指标/多空概率、双周期交易计划与全量实盘持仓诊断建议 |
| `POST` | `/api/ai/positions/{ticket}/apply-sltp` | 将 AI 建议的保护止损/止盈一键写入真实 MT5 持仓（遵守 MT5 算法交易权限） |
| `GET` | `/api/pipeline/health` | 10 大模块闭环健康诊断与 MT5 MCP 延迟统计 |
| `GET` | `/api/quantstats/report` | 查看 QuantStats 生成的完整 HTML 量化绩效报告 |

---

## 目录结构 Project Structure

```text
Tradebot/
├── .mcp.json.example                 # Claude Code MT5 MCP 配置模板
├── .codex/config.toml.example        # Codex MT5 MCP 配置模板
├── pyproject.toml                    # Python 3.12 依赖与 pytest 配置
├── run.sh                            # 一键启动脚本（含 NO_PROXY 保护）
├── docs/
│   ├── ARCHITECTURE.md               # 系统底层架构与安全风控设计
│   └── STRATEGY_TUNING.md            # XAUUSDz / USTECz / BTCUSDz 专项调优报告
├── tradebot/
│   ├── config.py                     # 全局配置、周期映射与风险硬限制
│   ├── mcp/mt5_client.py             # 异步 Streamable-HTTP MT5 MCP 客户端
│   ├── feeds/
│   │   ├── tick_bars.py              # 毫秒级 Tick 去重与 S5/S15/S30 K 线合成引擎
│   │   └── realtime_stream.py        # 500ms Watch River 与 Trade Tape 实时流
│   ├── indicators/talib_engine.py    # TA-Lib + Kalman/KAMA/CHOP/SuperTrend/OFI 指标引擎
│   ├── backtest/vectorbt_engine.py   # 6 策略家族 Walk-Forward VectorBT 进化引擎
│   ├── portfolio/skfolio_optimizer.py# skfolio 组合权重优化器
│   ├── analytics/quantstats_reporter.py # QuantStats 绩效指标与 HTML 报告
│   ├── strategies/
│   │   ├── grok_swarm_strategy.py    # Freqtrade 策略 + 6 路群体投票 + 蒙特卡洛退出模拟
│   │   └── symbol_profiles.py        # XAUUSDz / USTECz / BTCUSDz 专项调优注册表
│   ├── risk/
│   │   ├── compounding.py            # 小账户里程碑、反马丁连胜、时段雷达与新闻盾
│   │   └── guard.py                  # 独立确定性风控护卫（非 AI 不可绕过）
│   ├── execution/executor.py         # 纯 MT5 MCP 实盘执行、自动保本与 ATR 追踪止损
│   ├── storage/duckdb_store.py       # 线程安全 DuckDB 7 表分析存储
│   ├── scheduler/orchestrator.py     # APScheduler 闭环编排与实时遥测聚合
│   ├── api/server.py                 # FastAPI REST + WebSocket 服务
│   └── web/                          # v4.0 Visual Trading Block OS 前端（原生 HTML/CSS/JS）
├── user_data/                        # Freqtrade 策略导出目录与配置
└── tests/test_pipeline.py            # 风控、复利、专项调优、DuckDB 与实盘 MCP 集成测试
```

---

## 风险提示与安全守则 Disclaimer

- **实盘资金风险**：本系统直接连接真实 MetaTrader 5 账户，默认以 `MONITOR` 只读模式启动。请务必在充分理解每项风控参数、确认 MT5 工具栏「算法交易」状态及小仓位验证后再启用 `LIVE` 自动执行。
- **密钥安全**：`.mcp.json` 与 `.codex/config.toml` 已加入 `.gitignore`，请勿将任何真实 MT5 Token 或交易所 API Key 提交至公共仓库。
- 本项目仅供量化交易研究与工程学习使用，不构成任何投资建议，过往回测与样本外表现不代表未来收益。
