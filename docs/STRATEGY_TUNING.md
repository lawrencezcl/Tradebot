# 主力品种 Walk-Forward 专项策略调优报告 (XAUUSDz / USTECz / BTCUSDz)

本文档记录了对三大高流动性主力品种（黄金 `XAUUSDz`、纳斯达克 100 `USTECz`、比特币 `BTCUSDz`）基于 **Exness MT5 实时历史数据** 执行的微观结构画像与 **60% 样本内 / 40% 样本外（Walk-Forward）** 参数网格寻优结果。

---

## 1. 微观结构画像诊断

使用 `MT5MCPClient` 实时拉取各品种规格、`trade_order_calc_margin`、`trade_order_calc_profit`、1800 根 `M5` K 线与 1600 根 `M1` K 线，得到关键物理差异：

| 指标 | XAUUSDz (黄金) | USTECz (纳指) | BTCUSDz (比特币) |
|---|---:|---:|---:|
| 最小手数 `volume_min` | `0.01` | `0.05` | `0.01` |
| 最小手 1-ATR 美元风险 (`M5`) | **\$5.37**（偏高） | **\$1.82**（最优小账户复利） | **\$2.02** |
| `M5` 中位 ATR (`bps`) | `14.41 bps` | `13.63 bps` | **`42.68 bps`**（3 倍波幅） |
| 2-ATR 止盈 / 往返成本比 (`M5`) | `13.1x` | `12.4x` | **`38.8x`** |
| 趋势态占比 / 中位 CHOP | `67.4%` / `50.2` | `65.2%` / `51.7`（震荡最显著） | **`71.3%`** / `50.9` |
| 1 阶 / 2 阶收益自相关 | **`+0.0589`** / `-0.0140` | `-0.0411` / `-0.0224` | `-0.0425` / **`-0.1235`** |
| 亚/欧/美时段 ATR (`bps`) | `16.0 / 12.7 / 17.6` | `13.4 / 11.0 / 17.8` | `38.7 / 37.9 / 56.9`（24/7） |

### 关键结论
1. **黄金 (`XAUUSDz`)**：`0.01` 手的 `1-ATR` 波动已达 `\$5.37`，对 `\$700–\$1,000` 小账户而言止损必须紧致（`1.5 ATR ≈ \$8`）并提前在 **`+0.85R`** 触发保本，同时 `M1/秒级` 顺应其正自相关动量做回调顺势单。
2. **纳指 (`USTECz`)**：最小手单位风险最低（`\$1.82`），最适合 1/4 凯利精细复利缩放；但盘中扫损毛刺多，`M5` 需将 Kalman Z 门槛提升至 `1.85` 且限定 `CHOP > 50` 专吃扫损反抽，`M1` 需将 SuperTrend 放宽至 `3.2 ATR` 过滤假跌破。
3. **比特币 (`BTCUSDz`)**：波幅巨大且 `71.3%` 时间处于趋势波段，成本比高达 `38.8x`；`M5` 使用宽幅 `SuperTrend(2.8) + KAMA` 顺势回调配合 `1.65 ATR` 宽追踪止损吃满趋势主浪，`M1` 则利用其强烈的二阶负自相关（`-0.1235`）做深度插针 Kalman 回归（`Z=1.85, RSI2<10`），并豁免欧美时段限制（24/7）。

---

## 2. Walk-Forward 样本外实证结果

回测设置：**Exness Zero 真实双边成本 `2.2 bps` + `1.0 bps` 滑点缓冲（单边 `0.00016`）**，要求样本内（前 60%）至少 `6` 笔、样本外（后 40%）至少 `4` 笔交易：

| 品种 | 周期 | 基线 `EMA+RSI` OOS 胜率 | 冠军策略 | 样本内 (IS) 胜率 / PF | 样本外 (OOS) 胜率 / PF / 回撤 | 核心调优参数 |
|---|---|---:|---|---:|---:|---|
| **XAUUSDz** | `M5` | `25.0%` (`-3.18%`) | `Kalman_RSI2_MeanRev` | `62.2%` / `1.26` (`37t`) | **`71.4%` / `2.27` / `0.43%`** (`14t`) | `kalman_q=5e-5, z=1.60, rsi2<26, chop>44, SL 1.5 / TP 2.4 ATR` |
| **XAUUSDz** | `M1` | `27.5%` | `SuperTrend_KAMA_Pullback` | `75.0%` / `1.22` (`16t`) | **`72.7%` / `1.35` / `0.30%`** (`11t`) | `supertrend_mult=2.2, rsi3<44, ker>=0.30` |
| **USTECz** | `M5` | `13.1%` (`-4.02%`) | `Kalman_RSI2_MeanRev` | `50.0%` / `1.47` (`10t`) | **`75.0%` / `9.99` / `0.06%`** (`4t`) | `kalman_q=1e-4, z=1.85, rsi2<26, chop>50, SL 1.8 / TP 2.6 ATR` |
| **USTECz** | `M1` | `19.3%` | `SuperTrend_KAMA_Pullback` | `66.7%` / `1.21` (`9t`) | **`85.7%` / `8.73` / `0.22%`** (`7t`) | `supertrend_mult=3.2, rsi3<36, ker>=0.20` |
| **BTCUSDz** | `M5` | `25.0%` | `SuperTrend_KAMA_Pullback` | `80.0%` / `4.48` (`10t`) | **`87.5%` / `4.79` / `0.88%`** (`8t`) | `supertrend_mult=2.8, rsi3<36, ker>=0.20, SL 1.6 / TP 2.8 ATR` |
| **BTCUSDz** | `M1` | `21.7%` | `Kalman_RSI2_MeanRev` | `62.5%` / `2.59` (`8t`) | **`75.0%` / `6.79` / `0.22%`** (`4t`) | `kalman_q=5e-5, z=1.85, rsi2<10, chop>44` |

---

## 3. 如何扩展新的调优品种

所有专项调优参数均集中定义在 `tradebot/strategies/symbol_profiles.py` 的 `SYMBOL_TUNING_PROFILES` 字典中。新增品种只需添加一个 `SymbolTuningProfile` 实例，即可自动在以下 5 处生效：

1. `talib_engine.compute_talib_indicators()` 自动加载该品种专属 `kalman_q` 与 `supertrend_mult`；
2. `vectorbt_engine.run_vectorbt_grid_backtest()` 自动在进化网格中优先测试该预设；
3. `guard.DeterministicRiskGuard` 与 `executor.OrderExecutor` 自动套用该品种的 `sl_atr_mult` / `tp_atr_mult` / `cooldown_seconds` / `be_trigger_r` / `trail_atr_mult`；
4. 前端图表品种栏、评分阶梯自动点亮金色 `★` 标识；
5. 策略竞技场（Alpha Arena）与指标实验室自动渲染该品种调优卡片及一键应用按钮。
