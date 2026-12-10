# 系统架构与工程设计文档 (Architecture)

本文档详细介绍 **GROK // TRADING SYSTEM (v4.0)** 的底层数据流、MT5 MCP 通信协议、亚分钟级逐笔合成引擎、独立风控门禁及安全隔离设计。

---

## 1. MT5 MCP 通信协议 (`tradebot/mcp/mt5_client.py`)

本系统通过 **Streamable-HTTP JSON-RPC 2.0** 协议与本地 MetaTrader 5 MCP 服务通信（默认端口 `22346` 终端服务、`22345` MetaEditor 可选服务）：

1. **强制预检握手（Pre-flight）**：
   - `initialize` → 提取响应头 `Mcp-Session-Id` → 发送 `notifications/initialized` → 调用 `get_workspace_info` 验证账户与终端连接。
   - 使用 `httpx.AsyncClient(trust_env=False, timeout=15.0)` 显式绕过系统代理环境变量，彻底规避本地环回地址 `127.0.0.1` 触发 `HTTP 502` 的问题。
2. **图表与自定义指标发现**：
   - 启动时调用 `list_open_charts` 优先拉取用户在 MT5 中打开的全部图表及对应周期（如 `M5` / `H1`）。
   - 通过 `chart_get_indicator_state` 读取图表已挂载的 MQL5 自定义指标缓冲区（`SuperTrend`、`筹码峰 ChipPeak.ex5`），自动过滤 MQL5 空值（`inf` / `DBL_MAX`）。
3. **精准美元换算**：
   - 跨货币对及指数（如 `USDJPYz`、`JP225z`、`XAUUSDz`）的盈亏换算不能简单用 `contract_size` 近似；系统通过 `trade_order_calc_profit` 向经纪商实时查询 `1.0` 手移动单位价格对应的精确美元价值（`usd_unit_value`）并缓存。

---

## 2. 毫秒级逐笔 K 线合成引擎 (`tradebot/feeds/tick_bars.py`)

MetaTrader 5 原生最低周期为 `M1`，为了实现 **`5s / 15s / 30s`（`S5 / S15 / S30`）** 毫秒级精度，系统实现了增量式 `TickBarEngine`：

- **增量缓存与去重**：按品种维护滚动毫秒 Tick 缓冲区，按 `(time_ms, bid, ask)` 严格去重。
- **微结构特征聚合**：在重采样成严格递增 Unix 秒时间戳 OHLCV K 线的同时，逐桶计算：
  - `upticks` / `downticks` / `delta`
  - **OFI**（Order Flow Imbalance，订单流不平衡度）
  - **CVD**（Cumulative Volume Delta，累积成交量差）
  - **Tick VWAP**（逐笔加权成交均价）
  - **Tick Intensity**（相对 20 桶均值的逐笔爆发强度）
  - **Spread bps**（逐笔点差基点）
- **Pandas 3.x 时间戳兼容**：采用 `((index - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta(seconds=1)).astype(int)` 规避 Pandas 3.x 微秒级 `asi8` 分辨率变化导致的时间戳塌缩。

---

## 3. 闭环调度与线程安全存储

### APScheduler 四路定时任务 (`tradebot/scheduler/orchestrator.py`)
1. `fast_ticks`（每 `1s`）：刷新实时报价、更新 500ms Watch River 深度桶；若处于 `S5/S15/S30` 模式则增量重建秒级 K 线；若处于 `LIVE` 武装态则实时监控 MT5 持仓触发 **Auto Break-Even** 与 **ATR 追踪止损**。
2. `swarm_scan`（每 `5s`）：更新全品种指标与 6 路群体智能体投票评分（`TAPE`、`FLOW`、`BOOK`、`MM`、`ARB`、`MACRO`），计算多周期共振与 A+ 狙击卡片，将满足条件的信号送入独立风控护卫。
3. `mt5_account_sync`（每 `15s`）：同步 MT5 真实账户余额、净值、可用保证金、当前实盘持仓与图表自定义指标，写入净值历史。
4. `backtest_portfolio`（每 `300s`）：重新执行 6 策略家族 VectorBT Walk-Forward 进化、skfolio 组合权重优化与 QuantStats 绩效报告刷新。

### DuckDB 7 表分析存储 (`tradebot/storage/duckdb_store.py`)
- 表结构：`market_snapshots`、`tick_river`、`swarm_signals`、`orders_and_trades`、`backtest_runs`、`equity_history`、`agent_logs`。
- 全局 `threading.RLock()` 保证多线程读写安全；启动时自动调用 `purge_paper_trades()` 确保存储中仅保留 100% 真实 MT5 数据。

---

## 4. 独立确定性风控护卫 (`tradebot/risk/guard.py`)

系统严格贯彻「**AI 负责分析协同，确定性代码负责仓位与止损铁律**」原则。任何订单在到达 `trade_send_market_order` 前必须顺序通过全部硬拦截门禁：

1. `KILL_SWITCH`：人工急停开关触发立即阻断并撤防。
2. `NEWS_SHIELD`：隔夜展期窗（`21:50–22:15 UTC`）、新闻级 ATR 飙升（`>= 2.8x`）或点差异常扩张（`>= 8 bps`）拦截。
3. `BACKTEST_GATE`：VectorBT 历史回测门禁未通过前禁止开仓。
4. `DAILY_DD_CAP`：当日最大回撤 `>= 3.0%` 立即熔断。
5. `SCORE_LOW` / `EDGE_LOW` / `SPREAD_CAP`：综合评分、统计优势与点差上限校验。
6. `COST_RATIO_LOW`：使用未钳位原始 `raw_atr` 评估预期止盈空间，若 `TP_bps < 3.0 × (2.2 bps 往返手续费 + 实时点差)`，拒绝亚成本微观噪音入场。
7. `COOLDOWN` / `MAX_POSITIONS` / `ALREADY_OPEN`：分品种冷却时间、最大总持仓与同品种防重复开仓。
8. `MIN_LOT_RISK_HIGH` & `MARGIN_CAP`：采用 **1/4 Kelly** 结合回撤降档与反马丁连胜乘数计算手数；即使经纪商最小手数（`volume_min`）对应的止损风险超过账户净值 `4%`，或预估保证金超过可用保证金 `25%`，一律硬拦截。
9. **MT5 工具栏权限尊重**：绝不绕过 MT5 客户端原生 `experts_trade_allowed` 算法交易开关；当 MT5 工具栏算法交易关闭时，所有实盘下单与改单请求均安全拦截并记录日志。
