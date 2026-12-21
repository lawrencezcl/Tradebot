# Tradebot v7.4 — Local-First AI Quant Terminal (Kronos + JEV System-1 + Google Gemini + ICT SMC + MT5 MCP)

> **单页黑曜石机构级 AI 量化交易终端 · 本地 `Kronos-small`（100 根 × 100 路径实时预测）· TypeSafe AI `JEV` System-1 毫秒级校准去噪 · Google Gemini System-2 深度复核 · 原生 ICT SMC（FVG / OB / BOS / CHoCH / 流动性扫损 / OTE）· 纯 MT5 MCP 实时直连**
>
> *A 100% open-source, local-first MetaTrader 5 MCP quant terminal built on a zero-tab One-Page Obsidian cockpit (Axiom × Hyperliquid × nof1 aesthetic): Apple Silicon MPS `Kronos-small` 100-candle × 100-path probabilistic forecasting (~1.9s), TypeSafe AI `JEV` System-1 calibrated noise gate, Google Gemini (`google-genai`) System-2 review under hard Python risk rails, native `2.58ms` ICT Smart Money Concepts overlays on TradingView Lightweight Charts v4.2.3, Telegram alerts, and DuckDB Shadow Signal forward validation.*

---

## Preview (Privacy-Redacted Live Terminal)

![Kronos 100-Stick Forecast + JEV System-1 + Gemini + ICT](docs/assets/kronos_100stick_overview.png)

![800-Bar TradingView Chart with Native ICT SMC Overlay](docs/assets/tv_ict_smc_overlay.png)

<details>
<summary>点击展开完整单页黑曜石终端全景图 / Full One-Page Obsidian Terminal</summary>

![One-Page Obsidian Terminal](docs/assets/terminal_onepage_obsidian.png)

</details>

---

## 核心特性 Highlights (`v7.4`)

- **单页黑曜石机构终端（One-Page Obsidian Terminal · 中文 / EN 双语）**：
  - 借鉴 Axiom / Hyperliquid / nof1 极简暗黑机构层级，彻底告别多 Tab 割裂切换：14+ 实时模块同屏贯通（Kronos × JEV × Gemini 预测舞台、800 根 K 线 TradingView 主图、6 节点可开关 Trading Block 条 + AI CoT 推理流、多周期 AI 交易计划、MT5 实盘持仓诊断、复利引擎、3D 六路群体智能体环面、500ms 盘口深度、蒙特卡洛退出模拟与实时执行日志）。
  - 双字体排版规范（无衬线 UI + 等宽 `tabular-nums` 金融数据），全自动 1 秒 MT5 Tick K 线跳动与 15 秒实时预测无感刷新。
- **本地 `Kronos-small`（24.7M）未来 100 根 × 100 条独立路径实时预测**：
  - 无需 NVIDIA 显卡，直接在 Apple Silicon **MPS**（或 CPU）本地运行 `NeoQuasar/Kronos-small` + `Kronos-Tokenizer-base`。
  - **修复原版采样平均陷阱**：通过 KV-Cache 共享前缀批量独立解码（`412` 历史上下文 + `100` 预测 = `512` RoPE 安全上限），保留全部 **100 条独立蒙特卡洛未来轨迹**（实测 Apple MPS 仅 **`~1.9s–2.2s`**，支持 `24 / 50 / 100` 根切换），逐根统计 **100 条路径中先触止盈（TP）vs 先触止损（SL）** 概率与扣除真实点差滑点后的净期望值 `net_ev_r`。
  - **零前视历史回测 vs 50 次随机猜测基线**：计入真实双边成本，验证模型在目标品种上是否具备统计正 Alpha。
- **JEV Model（System-1 亚秒级校准门控）× Google Gemini（System-2 深度复核）双系统架构**：
  - **JEV System-1**：完整实现官方 TypeSafe AI `POST /v1/systemone`（`choice` + `noul` 校准概率）与 `GET /v1/models` 协议，将盘面/Kronos/ICT 特征转译为 `<400 token` 语义状态，输出 `FAST_PASS / ESCALATE_S2 / FAST_VETO` 路由并支持噪声熔断短路慢思考；未配 Key 时诚实降级为 `0.02ms` 本地校准量化快判（`LOCAL FALLBACK`）。
  - **Google Gemini System-2**：采用官方 `google-genai` SDK（`gemini-2.5-flash` / `gemini-2.5-pro`），在 Python 层执行不可绕过的硬风控护栏（不可推翻量化 `SKIP`、不可翻单、不可放宽止损、不可超配 `>1.0x`）。
- **原生 ICT Smart Money Concepts（SMC）引擎与 TradingView 实时图层**：
  - 纯 NumPy 实现 **`tradebot/indicators/ict_smc.py`**，800 根 K 线全量检测仅 **`2.58 ms`**：实时识别 **FVG / IFVG（含 50% CE 中线与回补进度）**、**Order Blocks（`+OB / -OB`）**、**BOS / CHoCH 市场结构**、**BSL / SSL / EQH / EQL 流动性池与 SWEEP 扫损标记**、**Premium / Discount / OTE（`0.618–0.786`）**。
  - 基于 TradingView Lightweight Charts v4.2.3 原生 **`ISeriesPrimitive`（`IctSmcPrimitive`）** 同时叠加在 800 根主图与 Kronos 预测图（精准截断于 `NOW` 虚线，绝不遮挡 100 根未来扇面），并同步注入 JEV 与 Gemini 上下文。
- **Telegram 实时推送 + DuckDB 影子信号追踪 + 100% 纯 MT5 实盘安全锁**：
  - 触发信号可自动推送至 Telegram Bot（带去重冷却与一键测试）；所有密钥仅加密/安全保存在 gitignored 本地 `.env.local` 中，页面永不回显明文。
  - **Shadow Signal Tracker** 在 DuckDB 中记录每次信号并用后续真实 MT5 K 线前瞻打分（`OPEN → HIT_TP / HIT_SL / EXPIRED`），零实盘风险验证信号质量。
  - 默认以 **`MONITOR`（只读监控）** 启动，严格遵守 MT5 桌面端 `experts_trade_allowed` 算法交易总开关与确定性 `DeterministicRiskGuard`。

---

## 系统双闭环架构 Architecture

```mermaid
flowchart LR
    M["Local MT5 MCP<br/>1s Live Ticks & 800-Bar OHLCV"] --> ICT["Pure-NumPy ICT SMC Engine<br/>FVG/IFVG · OB · BOS/CHoCH · LIQ · OTE (2.58ms)"]
    M --> K["Kronos-small (24.7M · Local MPS)<br/>412 Context → 100 Bars × 100 Independent Paths (~1.9s)"]
    K --> SIG["Path TP-Before-SL Pricing<br/>Same-Bar SL Tie-Break · Spread/Slippage Net EV"]
    ICT --> JEV["JEV System-1 Calibrated Gate<br/>TypeSafe /v1/systemone (or 0.02ms Local Fallback)<br/>FAST_PASS / ESCALATE_S2 / FAST_VETO"]
    SIG --> JEV
    JEV -->|"FAST_VETO (Short-Circuit)"| SKIP["SKIP + Shadow Log"]
    JEV -->|"PASS / ESCALATE"| GEM["Google Gemini System-2 (google-genai)<br/>Structured Thesis + Python Hard Risk Guardrails"]
    GEM --> OUT["One-Page Obsidian TV Terminal (LWC v4.2.3)<br/>Telegram Bot Alerts · DuckDB Shadow Tracker · MT5 Guard"]
```

更多底层设计与风控护栏请查阅：[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

---

## 真实 MT5 历史回测实证 Highlights

基于真实 MT5 历史数据（标准 `$1,000` 模型组合口径，零前视，计入保守双边点差 + 手续费 + 滑点）：

### 1. `USTECz` 5 分钟（M5）3,000 根真实 K 线实测（`5.20 bps` 双边成本）

| 策略 / 引擎 | 笔数 | 胜率 | 盈亏比 (PF) | 收益 | 最大回撤 | 关键发现 |
|---|---:|---:|---:|---:|---:|---|
| `Baseline_EMA_RSI` | 241 | 21.58% | 0.54 | -13.39% | 16.09% | 高频传统指标在真实成本下持续失血 |
| `Tick_Kalman_OFI_Sniper` | 9 | **100.0%** | **99.0** | +1.81% | **0.34%** | 超高选择性狙击（IS 4/4, OOS 5/5） |
| `VWAP_OFI_Snapback` | 13 | 69.23% | 2.26 | +0.43% | 0.24% | OOS 胜率 `75.0%` |
| `Random Baseline` (50 次均值) | 21 | 44.86% | 0.998 | -1.04% | 5.65% | 零技巧对照基准（`-0.0487R`） |
| `Kronos-small` 原始信号 (48 滚动窗) | 21 | 42.86% | 1.174 | +1.94% | 5.30% | 相对随机基线收益 Alpha **`+2.98%`** |
| **`Kronos + JEV System-1 过滤后`** | **14** | **42.86%** | **1.264** | **+2.01%** | **2.48%** *(↓53%)* | 拦截 7 笔噪声交易，**最大回撤腰斩 53%，期望值 +50%** |

- **时段归因**：美盘现金（`13:00–21:00 UTC`，`+2.553R`，PF `1.55`）与欧盘（`07:00–13:00 UTC`，`+1.023R`，PF `2.56`）贡献核心盈利；尾盘（`21:00–24:00 UTC`，`-1.879R`，PF `0.483`）为主要回撤源。
- **跨品种 M15 Kronos vs 随机基线**：`XAUUSDz M15`（`53.33%` vs `46.67%` → `EDGE_CONFIRMED`）；`BTCUSDz M15`（`55.56%` vs `34.89%` → `EDGE_CONFIRMED`）。

更多品种 Walk-Forward 专项调优报告见：[docs/STRATEGY_TUNING.md](docs/STRATEGY_TUNING.md)

---

## 快速开始 Quick Start

### 1. 环境准备（Python 3.12 + `uv`）

```bash
git clone https://github.com/lawrencezcl/Tradebot.git
cd Tradebot

uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e .
```

> 可选：如需本地运行 `Kronos-small`（Apple Silicon MPS / CPU）与 Google Gemini SDK：
> ```bash
> uv pip install torch huggingface-hub einops safetensors google-genai
> ```
> 首次预测或在界面点击 **加载模型** 时会自动从 Hugging Face 下载并本地缓存 `NeoQuasar/Kronos-small` 与 `NeoQuasar/Kronos-Tokenizer-base`。

### 2. 配置本地 MT5 MCP 与可选 AI / Telegram 凭证

```bash
cp .mcp.json.example .mcp.json
cp .codex/config.toml.example .codex/config.toml
```

- **MT5 MCP**：填入本地 MetaTrader 5 MCP 服务端的 Bearer Token（或设置环境变量 `MT5_MCP_TOKEN`、`MT5_TERMINAL_MCP_URL=http://127.0.0.1:22346/mcp`）。
- **Google Gemini / TypeSafe JEV / Telegram（可选）**：启动后可直接在网页 Kronos 面板右上角点击 **`⚙ 配置`** 安全填入 `GEMINI_API_KEY`、`TYPESAFE_API_KEY`、`TELEGRAM_BOT_TOKEN` 与 `TELEGRAM_CHAT_ID`（保存在本地 gitignored `.env.local`）。未填写时系统自动以诚实标注的本地校准量化回退运行。

### 3. 启动单页终端

```bash
./run.sh
```

打开浏览器访问：**http://127.0.0.1:8787/**

### 4. 运行自动化测试

```bash
NO_PROXY=127.0.0.1,localhost .venv/bin/pytest -v tests/test_ict_smc.py tests/test_jev.py tests/test_kronos.py tests/test_kronos_api.py
```

---

## 核心 API 接口一览

| 方法 | 路径 | 说明 |
|---|---|---|
| `GET` / `WS` | `/api/state`, `/ws/live` | 全量实时终端状态 + 1s Tick 与 `kronos_update` 实时推送 |
| `GET` | `/api/candles/{symbol}?limit=800` | 最高 1200 根历史 K 线、指标、成交量分布与原生 **ICT SMC (`ict`)** 数据 |
| `GET` | `/api/kronos/status` | Kronos 模型状态（MPS/CPU）、实时自动预测、JEV / Gemini / Telegram 与影子追踪状态 |
| `POST` | `/api/kronos/predict` | 运行 `Kronos-small`（默认 100 根 × 100 路径）→ JEV System-1 → Gemini System-2 级联研判 |
| `POST` | `/api/kronos/auto` | 控制基于 MT5 实时行情的自动预测循环（新 K 线 / 异动 / 定时） |
| `POST` | `/api/kronos/jev/judge`, `/jev/test` | 独立亚秒级 JEV System-1 快速校准判断与 API 连通性测试 |
| `POST` | `/api/kronos/backtest` | 零前视 Kronos vs 50 次随机猜测基线历史回测 |
| `POST` | `/api/kronos/config`, `/telegram/test` | 安全保存脱敏配置至 `.env.local` 与测试 Telegram 推送 |
| `GET` | `/api/ai/analysis` | 短中线（`M5 / H1`）多周期 AI 形态/指标矩阵与实盘持仓风险诊断 |
| `POST` | `/api/control/mode`, `/kill-switch` | 安全切换 `monitor` / `live` 与急停开关 |

---

## 欢迎共建 Contributing & Roadmap

这是一个面向社区持续演进的开源量化终端，欢迎量化交易员、AI 工程师、MQL5 开发者与前端同好一起提交 Issue / PR：

- **多数据源适配**：接入 Binance / Bybit / Hyperliquid / IBKR 实时行情适配器（与本地 MT5 MCP 并行可选）
- **ICT + Kronos 融合因子研究**：基于 `tradebot/indicators/ict_smc.py` 与 `tradebot/kronos/` 贡献跨品种零前视回测报告
- **多模型 System-1 / System-2 扩展**：支持自定义本地 ONNX / MLX 校准头、更多开源时序基座模型与 LLM 提供商
- **前端体验与插件**：自定义快捷键、多图表同屏布局与更多 TradingView Lightweight Charts 原生 Primitive 图层

---

## 风险提示与安全守则 Disclaimer

- **开源研究软件，不构成投资建议**：历史回测与样本外表现均不代表未来收益。
- **实盘安全机制**：默认以 `MONITOR` 只读模式启动；在充分验证策略、理解风控规则并确认 MT5 桌面端「算法交易」状态前，请勿启用自动实盘执行。
- **密钥隔离**：`.mcp.json`、`.codex/config.toml`、`.env*` 与 `data/*.duckdb` 均已加入 `.gitignore`，切勿将任何个人 Token、API Key 或真实账户资金截图提交至公共仓库。
