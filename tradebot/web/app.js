(() => {
  "use strict";

  // ===== OBSIDIAN INSTITUTIONAL PALETTE =====
  const PAL = {
    bg: "#07090d",
    panel: "#0c1017",
    accent: "#2dd4bf",
    emerald: "#10d88b",
    coral: "#f43f5e",
    amber: "#f59e0b",
    purple: "#8b5cf6",
    sky: "#38bdf8",
    slate: "#64748b",
    text: "#edf2f8",
    text2: "#94a3b8",
    dim: "#5e708a",
  };

  // ===== BILINGUAL I18N DICTIONARY (中文 / EN) =====
  const I18N = {
    zh: {
      brand_sub: "AI 量化终端",
      brand_tag: "MT5 LIVE",
      btn_alpha_lab: "指标实验室",
      modal_alpha_title: "高胜率指标实验室 — 5s/15s/30s 逐笔 & 多周期 6 家族胜率竞技场",
      btn_run_explore: "🔬 运行实证探索",
      btn_exploring: "探索回测中...",
      btn_alpha_auto: "自动优选冠军",
      btn_pin_alpha: "采用此策略",
      regime_trend: "趋势延续",
      regime_range: "震荡回归",
      cot_badge: "AI 实时决策推理",
      panel_ai_analyst: "AI 短中线智能分析与交易计划",
      btn_ai_refresh: "刷新AI",
      ai_patterns_lbl: "技术形态识别 (M5 / H1)",
      ai_ind_lbl: "技术指标矩阵 (M5 vs H1)",
      panel_ai_pos: "AI 现有持仓深度分析与操盘建议",
      sub_ai_pos: "止损核查 · 单ATR风险 · M5/H1共振 · 一键补设SL/TP",
      panel_compound: "小账户复利引擎",
      sub_compound: "阶梯复利 · +1R保本 · ATR追踪 · 时段与新闻护盾",
      prof_monk: "僧侣稳健",
      prof_sniper: "狙击复利",
      prof_turbo: "极速加速",
      btn_shield_on: "🛡 新闻盾:开",
      btn_shield_off: "🛡 新闻盾:关",
      ckpi_risk: "单笔风险",
      ckpi_floor: "利润保护底",
      ckpi_proj: "30笔复利预测",
      comp_chart_lbl: "30 笔几何复利增长曲线 (保守 / 基准 / 乐观)",
      kpi_scans: "扫描",
      kpi_edge: "优势",
      kpi_prob: "胜率",
      kpi_cycle: "周期",
      btn_backtest: "回测",
      btn_backtest_run: "回测中...",
      btn_quantstats: "绩效",
      btn_pipeline: "10模块",
      btn_kill: "急停",
      btn_kill_active: "已急停",
      btn_pairs: (n) => `交易对 (${n})`,
      btn_mode_monitor: "实盘自动: 关",
      btn_mode_live: "实盘自动: 开",
      btn_lang: "EN / 中文",
      live_feed: "实时成交流",
      panel_wallet: "账户与资金",
      wallet_hero_lbl: "MT5 实盘净值 / 实时浮盈",
      sub_mt5_bal: "账户余额",
      sub_mt5_free: "可用保证金",
      sub_mt5_hist: "MT5历史",
      outcome_matrix_lbl: "胜负矩阵 (6×6)",
      win_lbl: (v) => `胜率 ${v}%`,
      panel_entanglement: "相关性纠缠图",
      avg_corr_lbl: (v) => `平均 |ρ| ${v}`,
      panel_microfish: "群体智能体",
      sub_microfish: "六路投票 · MT5 实时 · SuperTrend + 筹码峰",
      mf_wave_lbl: "群体优势振荡波",
      mf_density_lbl: "概率密度分布",
      panel_river: "盘口逐笔流",
      sub_river: "MT5 MCP 毫秒逐笔与价差深度 · 500MS",
      panel_edge: "优势振荡器",
      sub_edge: "模型概率 VS 市场隐含 VS 动量流",
      edge_model_p: "模型概率",
      edge_veloc: "速率",
      panel_mc: "蒙特卡洛退出模拟",
      sub_mc: "100条 GBM 路径模拟",
      mc_ptp: "止盈概率",
      mc_psl: "止损概率",
      mc_sharpe: "路径夏普",
      mc_ev: "期望收益",
      mc_hold: "预计持仓",
      mc_var: "尾部风险",
      panel_ladder: "交易对评分阶梯",
      sub_ladder: "入场 >= 60 · 正期望 · 按最高分排序",
      mt5_direct_tag: "MT5 实盘直连",
      panel_quant: "量化K线图表",
      btn_select_pairs: "⚙ 选交易对",
      panel_scoremix: "评分分布",
      sub_scoremix: "最近90次评分直方图 | 评分流",
      panel_tape: "实时成交带",
      sub_tape: "MT5 逐笔气泡与当前持仓",
      empty_pos: "暂无持仓 · 正在扫描 MT5 打开交易对 (入场 >= 60 · 优势 >= 2.5¢)",
      open_pos_cnt: (n) => `${n} 持仓`,
      btn_close: "平仓",
      panel_log: "智能体执行日志",
      sub_log: "六路智能体 · 独立风控 · MT5 MCP",
      guard_on: "风控拦截已开启",
      guard_kill: "紧急停止已触发",
      algo_on: "算法开",
      algo_locked: "算法锁",
      mt5_disc: "MT5: 未连接",
      action_map: { ENTRY: "入场", HOLD: "观察", WAIT: "等待" },
      tag_map: { TRADE: "成交", VETO: "拦截", HOLD: "观望", SCAN: "扫描", VBT: "回测", MCP: "MT5" },
      track_names: {
        TAPE: "逐笔 TAPE",
        FLOW: "趋势 FLOW",
        BOOK: "盘口 BOOK",
        MM: "筹码 MM",
        ARB: "周期 ARB",
        MACRO: "宏观 MACRO",
      },
      marquee:
        "100% MT5 实盘直连 ◆ GROK // AI 量化交易系统 ◆ 纯 MT5 MCP 市场数据 ◆ 10模块闭环流水线 ◆ 优势 >= 2.5¢ ◆ 1/4 凯利仓位 ◆ 六路智能体协同 ◆ 独立风控拦截开启 ◆ 价差 < 3¢ ◆ 单笔风险上限 2% ◆ 90秒冷却 ◆ 日最大回撤 3% 急停 ◆  ",
      modal_pairs_title: "选择交易对 — MT5 当前打开图表 & 全部品种（100% MT5 MCP 数据）",
      btn_sync_all: "🔄 同步全部 MT5 打开图表",
      btn_sync_m5: "⚡ 仅选 MT5 M5 图表",
      btn_sync_h1: "🕐 仅选 MT5 H1 图表",
      btn_check_all: "全选当前列表",
      btn_clear_sel: "清空",
      btn_apply_pairs: "应用所选交易对并运行策略",
      btn_applying: "应用中...",
      btn_cancel: "取消",
      pairs_search_ph: "搜索 MT5 全部品种 (如 XAU, USTEC, BTC, EURUSD, US30)...",
      pairs_open_hdr: (n) => `MT5 当前已打开图表 (${n} 个 — 优先推荐)`,
      pairs_cat_hdr: (n) => `MT5 市场报价 / 全部可交易品种 (共 ${n} 个)`,
      pairs_sel_summary: (n) => `已选择 ${n} 个交易对`,
      modal_pipe_title: "10模块闭环流水线 & MT5 MCP 诊断状态",
      modal_qs_title: "QuantStats 自动化策略绩效报告（模块 04）",
      btn_open_tab: "新标签打开",
      modal_live_title: "⚠ 确认开启 MT5 实盘交易模式？",
      modal_live_warn: "当前连接的 MT5 账户为真实资金账户（请核对顶栏服务器与净值）。",
      modal_live_sub:
        "所有订单均受独立确定性风控程序严格限制（评分 >= 60、优势 >= 2.5¢、价差 < 3¢、1/4 凯利仓位且单笔风险上限 2%、90 秒冷却、日最大回撤 3% 急停，并遵守 MT5 工具栏算法交易开关权限）。",
      btn_confirm_live: "确认开启 MT5 实盘自动执行",
      btn_stay_monitor: "保持只读监控",
      kr_title: "Kronos × Gemini 概率预测引擎",
      kr_badge_in: (n) => `${n} 输入`,
      kr_badge_out: (n) => `${n} 预测`,
      kr_badge_paths: (n) => `${n} 路径`,
      kr_btn_predict: "▶ 运行预测",
      kr_btn_predicting: "Kronos 推理中",
      kr_btn_backtest: "回测 vs 随机",
      kr_btn_backtesting: "回测中",
      kr_btn_setup: "加载模型",
      kr_btn_config: "⚙ 配置",
      kr_leg_paths: "样本路径",
      kr_zone_tag: (n) => `未来 ${n} 根 · 概率预测`,
      kr_empty: "暂无 Kronos 预测 · 点击「运行预测」基于 MT5 最近 512 根 K 线生成 100 条未来路径",
      kr_outcome_lbl: "100 条路径 TP / SL 先触统计",
      kr_dir: "方向",
      kr_tp_first: "止盈先触",
      kr_sl_first: "止损先触",
      kr_neither: "均未触及",
      kr_gemini_lbl: "Gemini 风控审核决策",
      kr_size: "仓位倍数",
      kr_conf: "置信度",
      kr_invalid: "失效价",
      kr_btn_tg_test: "测试 Telegram",
      kr_bt_lbl: "Walk-Forward 回测：Kronos vs 随机基准",
      kr_metric: "指标",
      kr_random: "随机基准",
      kr_bt_empty: "暂无回测 · 点击「回测 vs 随机」",
      kr_shadow_lbl: "影子信号验证 (不动用实盘资金)",
      kr_sh_empty: "暂无影子信号 · EXECUTE / REDUCE_SIZE 信号将自动记录并用后续真实 K 线验证",
      kr_cfg_title: "Kronos × JEV × Gemini × Telegram 配置",
      kr_cfg_tg_enable: "启用 Telegram 信号推送 (EXECUTE / REDUCE_SIZE)",
      kr_cfg_note: "密钥仅存储于本机已忽略的配置文件；留空则保持原值，界面只显示掩码。",
      kr_cfg_save: "保存配置",
      kr_live_lbl: "LIVE 自动预测",
      kr_back_latest: "↺ 回到最新",
      kr_ago: (s) => (s < 60 ? `${s}秒前` : s < 3600 ? `${Math.floor(s / 60)}分前` : `${Math.floor(s / 3600)}小时前`),
      kr_trig: { new_bar: "新K线", price_move: "价格异动", interval: "定时", manual: "手动", symbol_change: "切换品种", timeframe_change: "切换周期", symbol_or_tf_change: "切换", pred_len_change: "切换", horizon_change: "切换", startup: "启动" },
      kr_jev_lbl: "JEV System-1 快速校准判断",
      kr_btn_jev: "⚡ JEV 判断",
      kr_jev_action: "建议动作",
      kr_jev_veto_conf: "否决置信度",
      kr_jev_quality: "信号质量",
      kr_btn_jev_test: "测试 JEV",
      kr_cfg_jev_veto: "FAST_VETO 时跳过 Gemini (System-2 短路)",
      kr_jev_regimes: { clean_trend: "干净趋势", mean_rev: "均值回归", chop_trap: "震荡陷阱", tail_risk: "尾部风险" },
      kr_sh_rules: "规则：EXECUTE / REDUCE_SIZE 信号按 Kronos 括号 (1.5·ATR 止损 / 2R 目标) 在后续预测窗口 (pred_len 根) 真实 MT5 K 线上逐根评估；同一根先触 SL 保守计；不下任何实盘订单。",
      kr_offline: "KRONOS 后端未就绪",
      kr_metrics: { wr: "胜率", pf: "盈亏比 PF", ret: "总收益", dd: "最大回撤", sharpe: "夏普", avgr: "平均 R", trades: "交易数" },
      kr_sh_kpis: { total: "信号", open: "持有中", wr: "胜率", r: "累计 R" },
    },
    en: {
      brand_sub: "QUANT TERMINAL",
      brand_tag: "MT5 LIVE",
      btn_alpha_lab: "ALPHA LAB",
      modal_alpha_title: "HIGH-WIN-RATE ALPHA LAB — 5s/15s/30s TICK & MTF 6-FAMILY ARENA",
      btn_run_explore: "🔬 Run Exploration",
      btn_exploring: "EXPLORING...",
      btn_alpha_auto: "Auto Champion",
      btn_pin_alpha: "Pin Alpha",
      regime_trend: "TRENDING",
      regime_range: "RANGING",
      cot_badge: "AI DECISION RATIONALE",
      panel_ai_analyst: "AI MULTI-HORIZON ANALYST & PLANS",
      btn_ai_refresh: "Refresh AI",
      ai_patterns_lbl: "DETECTED PATTERNS (M5 / H1)",
      ai_ind_lbl: "INDICATOR MATRIX (M5 vs H1)",
      panel_ai_pos: "AI LIVE POSITION ADVISOR",
      sub_ai_pos: "SL AUDIT · 1-ATR RISK · M5/H1 BIAS · APPLY SL/TP",
      panel_compound: "COMPOUNDING ENGINE",
      sub_compound: "MILESTONE LADDER · +1R BE · ATR TRAIL · KILLZONE & NEWS SHIELD",
      prof_monk: "MONK",
      prof_sniper: "SNIPER",
      prof_turbo: "TURBO",
      btn_shield_on: "🛡 SHIELD:ON",
      btn_shield_off: "🛡 SHIELD:OFF",
      ckpi_risk: "RISK / TRADE",
      ckpi_floor: "EQUITY FLOOR",
      ckpi_proj: "30-TRADE PROJ",
      comp_chart_lbl: "30-TRADE GEOMETRIC COMPOUNDING CURVE (CONS / BASE / OPT)",
      kpi_scans: "SCANS",
      kpi_edge: "EDGE",
      kpi_prob: "PROB",
      kpi_cycle: "CYCLE",
      btn_backtest: "BACKTEST",
      btn_backtest_run: "RUNNING...",
      btn_quantstats: "STATS",
      btn_pipeline: "10-MOD",
      btn_kill: "KILL",
      btn_kill_active: "KILL: ON",
      btn_pairs: (n) => `PAIRS (${n})`,
      btn_mode_monitor: "AUTO: OFF",
      btn_mode_live: "AUTO: LIVE",
      btn_lang: "中文 / EN",
      live_feed: "LIVE FEED",
      panel_wallet: "WALLET",
      wallet_hero_lbl: "MT5 REAL EQUITY / FLOATING PNL",
      sub_mt5_bal: "BALANCE",
      sub_mt5_free: "MARGIN",
      sub_mt5_hist: "MT5 HIST",
      outcome_matrix_lbl: "OUTCOME MATRIX (6×6)",
      win_lbl: (v) => `WIN ${v}%`,
      panel_entanglement: "ENTANGLEMENT",
      avg_corr_lbl: (v) => `AVG |ρ| ${v}`,
      panel_microfish: "MICROFISH",
      sub_microfish: "SWARM POLL · SIX TRACKS · MT5 LIVE · SuperTrend + ChipPeak",
      mf_wave_lbl: "SWARM OSCILLATOR WAVE",
      mf_density_lbl: "PROBABILITY DENSITY HISTOGRAM",
      panel_river: "WATCH RIVER",
      sub_river: "MT5 MCP MILLISECOND TICKS & SPREAD DEPTH · 500MS",
      panel_edge: "EDGE OSCILLATOR",
      sub_edge: "MODEL VS IMPLIED VS SHARP FLOW",
      edge_model_p: "MODEL P",
      edge_veloc: "VELOC",
      panel_mc: "EXIT SIMULATOR",
      sub_mc: "MONTE CARLO · 100 GBM PATHS",
      mc_ptp: "P(TP)",
      mc_psl: "P(SL)",
      mc_sharpe: "SHARPE",
      mc_ev: "EV %",
      mc_hold: "HOLD",
      mc_var: "VAR 5%",
      panel_ladder: "SCORE LADDER",
      sub_ladder: "ENTRY >= 60 · +EV IN · SORTED BY SCORE",
      mt5_direct_tag: "MT5 LIVE DIRECT",
      panel_quant: "QUANT METRICS",
      btn_select_pairs: "⚙ PAIRS",
      panel_scoremix: "SCORE MIX",
      sub_scoremix: "LAST 90 SCORES BY BAND | SCORE STREAM",
      panel_tape: "TRADE TAPE",
      sub_tape: "MT5 TICK BUBBLES & OPEN POSITIONS",
      empty_pos: "No open positions · Scanning MT5 open pairs (ENTRY >= 60 · EDGE >= 2.5¢)",
      open_pos_cnt: (n) => `${n} OPEN`,
      btn_close: "CLOSE",
      panel_log: "AGENT LOG",
      sub_log: "SIX AGENTS · GUARD VETO · MT5 MCP",
      guard_on: "GUARD VETO ON",
      guard_kill: "KILL SWITCH ENGAGED",
      algo_on: "ALGO ON",
      algo_locked: "ALGO LOCKED",
      mt5_disc: "MT5: DISCONNECTED",
      action_map: { ENTRY: "ENTRY", HOLD: "HOLD", WAIT: "WAIT" },
      tag_map: { TRADE: "TRADE", VETO: "VETO", HOLD: "HOLD", SCAN: "SCAN", VBT: "VBT", MCP: "MCP" },
      track_names: {
        TAPE: "TAPE",
        FLOW: "FLOW",
        BOOK: "BOOK",
        MM: "MM",
        ARB: "ARB",
        MACRO: "MACRO",
      },
      marquee:
        "100% MT5 LIVE DIRECT ◆ GROK // TRADING SYSTEM ◆ PURE MT5 MCP DATA ◆ 10-MODULE CLOSED LOOP ◆ EDGE >= 2.5¢ ◆ 1/4 KELLY ◆ SIX AGENTS ◆ GUARD VETO ON ◆ SPREAD < 3¢ ◆ RISK CAP 2% ◆ COOLDOWN 90s ◆ DAILY DD STOP 3% ◆  ",
      modal_pairs_title: "SELECT TRADING PAIRS — MT5 OPEN CHARTS & ALL SYMBOLS (100% MT5 MCP DATA)",
      btn_sync_all: "🔄 Sync All MT5 Open Charts",
      btn_sync_m5: "⚡ MT5 M5 Charts Only",
      btn_sync_h1: "🕐 MT5 H1 Charts Only",
      btn_check_all: "Select All",
      btn_clear_sel: "Clear",
      btn_apply_pairs: "Apply Selected Pairs & Run Pipeline",
      btn_applying: "APPLYING...",
      btn_cancel: "Cancel",
      pairs_search_ph: "Search all MT5 broker symbols (e.g. XAU, USTEC, BTC, EURUSD, US30)...",
      pairs_open_hdr: (n) => `MT5 Currently Open Charts (${n} charts — Recommended)`,
      pairs_cat_hdr: (n) => `MT5 Market Watch & Broker Catalog (${n} total)`,
      pairs_sel_summary: (n) => `${n} trading pairs selected`,
      modal_pipe_title: "10-MODULE CLOSED-LOOP PIPELINE & MT5 MCP DIAGNOSTICS",
      modal_qs_title: "QUANTSTATS AUTOMATED STRATEGY TEARSHEET (MODULE 04)",
      btn_open_tab: "OPEN FULL TAB",
      modal_live_title: "⚠ ARM LIVE MT5 REAL-MONEY EXECUTION?",
      modal_live_warn: "The connected MT5 account is a REAL MONEY account (verify server & equity in the top bar).",
      modal_live_sub:
        "All orders remain strictly gated by the independent deterministic Risk Guard (Score >= 60, Edge >= 2.5¢, Spread < 3¢, 1/4 Kelly capped at 2% equity risk, 90s cooldown, 3% daily drawdown stop, and MT5 toolbar Algo Trading permission).",
      btn_confirm_live: "CONFIRM & ARM LIVE MT5",
      btn_stay_monitor: "STAY IN MONITOR MODE",
      kr_title: "KRONOS × GEMINI FORECAST ENGINE",
      kr_badge_in: (n) => `${n} IN`,
      kr_badge_out: (n) => `${n} OUT`,
      kr_badge_paths: (n) => `${n} PATHS`,
      kr_btn_predict: "▶ Run Forecast",
      kr_btn_predicting: "Kronos running",
      kr_btn_backtest: "Backtest vs Random",
      kr_btn_backtesting: "Backtesting",
      kr_btn_setup: "Load Model",
      kr_btn_config: "⚙ Config",
      kr_leg_paths: "Sample paths",
      kr_zone_tag: (n) => `NEXT ${n} · FORECAST`,
      kr_empty: "No Kronos forecast yet · Click “Run Forecast” to sample 100 future paths from the latest 512 MT5 bars",
      kr_outcome_lbl: "100-PATH TP / SL FIRST-TOUCH",
      kr_dir: "DIR",
      kr_tp_first: "TARGET 1st",
      kr_sl_first: "STOP 1st",
      kr_neither: "NEITHER",
      kr_gemini_lbl: "GEMINI RISK REVIEW",
      kr_size: "SIZE ×",
      kr_conf: "CONFIDENCE",
      kr_invalid: "INVALIDATION",
      kr_btn_tg_test: "Test Telegram",
      kr_bt_lbl: "WALK-FORWARD: KRONOS vs RANDOM BASELINE",
      kr_metric: "METRIC",
      kr_random: "RANDOM",
      kr_bt_empty: "No backtest yet · Click “Backtest vs Random”",
      kr_shadow_lbl: "SHADOW SIGNAL TRACKER (NO REAL MONEY)",
      kr_sh_empty: "No shadow signals yet · EXECUTE / REDUCE_SIZE signals are logged and validated on subsequent real MT5 bars",
      kr_cfg_title: "KRONOS × JEV × GEMINI × TELEGRAM CONFIG",
      kr_cfg_tg_enable: "Enable Telegram signal alerts (EXECUTE / REDUCE_SIZE)",
      kr_cfg_note: "Secrets are stored only in a local git-ignored file; blank fields keep existing values. Only masked values are shown.",
      kr_cfg_save: "Save Config",
      kr_live_lbl: "LIVE AUTO",
      kr_back_latest: "↺ Latest",
      kr_ago: (s) => (s < 60 ? `${s}s ago` : s < 3600 ? `${Math.floor(s / 60)}m ago` : `${Math.floor(s / 3600)}h ago`),
      kr_trig: { new_bar: "NEW BAR", price_move: "MOVE", interval: "INTERVAL", manual: "MANUAL", symbol_change: "SWITCH", timeframe_change: "SWITCH", symbol_or_tf_change: "SWITCH", pred_len_change: "SWITCH", horizon_change: "SWITCH", startup: "STARTUP" },
      kr_jev_lbl: "JEV SYSTEM-1 FAST JUDGE",
      kr_btn_jev: "⚡ Judge",
      kr_jev_action: "ACTION",
      kr_jev_veto_conf: "VETO CONF",
      kr_jev_quality: "SIGNAL QUALITY",
      kr_btn_jev_test: "Test JEV",
      kr_cfg_jev_veto: "Skip Gemini on FAST_VETO (System-2 short-circuit)",
      kr_jev_regimes: { clean_trend: "CLEAN TREND", mean_rev: "MEAN REV", chop_trap: "CHOP TRAP", tail_risk: "TAIL RISK" },
      kr_sh_rules: "Rules: EXECUTE / REDUCE_SIZE signals are evaluated bar-by-bar on the next pred_len real MT5 bars using the Kronos bracket (1.5·ATR stop / 2R target); same-bar ties count as SL; no real orders are ever placed.",
      kr_offline: "KRONOS BACKEND OFFLINE",
      kr_metrics: { wr: "Win rate", pf: "Profit factor", ret: "Total return", dd: "Max drawdown", sharpe: "Sharpe", avgr: "Avg R", trades: "Trades" },
      kr_sh_kpis: { total: "SIGNALS", open: "OPEN", wr: "WIN", r: "TOTAL R" },
    },
  };

  let lang = localStorage.getItem("grok_lang") || "zh";
  if (lang !== "zh" && lang !== "en") lang = "zh";
  const T = (key) => I18N[lang][key] ?? I18N.en[key] ?? key;

  let focusSymbol = "";
  let periodOverride = "AUTO";
  let latestState = null;
  let symbolsCatalogCache = null;
  let modalSelectedSet = new Set();
  let torusAngle = 0;
  let sfxEnabled = false;
  let audioCtx = null;

  let tvChart = null;
  let candleSeries = null;
  let kalmanSeries = null;
  let vwapSeries = null;
  let kamaSeries = null;
  let stPriceLine = null;
  let chipPriceLine = null;
  let lastCandleFetch = 0;
  let alphaLabPeriod = "S30";
  let latestAiData = null;
  let lastAiFetch = 0;

  const prevTicks = Object.create(null);

  const $ = (id) => document.getElementById(id);

  // Compact, collision-free Trading Block titles (full backend title kept in tooltip)
  const TB_SHORT = {
    feed: { zh: "MT5 逐笔源", en: "MT5 TICKS" },
    mtf_gate: { zh: "多周期共振", en: "MTF GATE" },
    alpha: { zh: "策略核", en: "ALPHA CORE" },
    news_shield: { zh: "新闻成本盾", en: "NEWS SHIELD" },
    anti_martingale: { zh: "复利保本", en: "KELLY + BE" },
    exec: { zh: "实盘路由", en: "LIVE ROUTER" },
  };

  // Cap a scroll list's height to whole child rows so no row is ever sliced in half.
  // Two passes: the first pass may add a scrollbar that re-wraps rows, the second re-measures.
  function fitWholeRows(list, cap) {
    if (!list) return;
    const snap = () => {
      const kids = Array.from(list.children);
      if (!kids.length) return;
      const gap = parseFloat(getComputedStyle(list).rowGap) || 0;
      let total = 0;
      for (let i = 0; i < kids.length; i++) {
        const h = kids[i].getBoundingClientRect().height + (i > 0 ? gap : 0);
        if (total + h > cap + 0.5 && i > 0) break;
        total += h;
      }
      list.style.maxHeight = `${Math.ceil(total)}px`;
    };
    list.style.maxHeight = "none";
    snap();
    snap();
    list.dataset.fitCap = String(cap);
  }

  let fitResizeTimer = null;
  window.addEventListener("resize", () => {
    clearTimeout(fitResizeTimer);
    fitResizeTimer = setTimeout(() => {
      document.querySelectorAll("[data-fit-cap]").forEach((el) => fitWholeRows(el, Number(el.dataset.fitCap)));
    }, 120);
  });

  function fmtUSDc(v) {
    const n = Math.abs(Number(v || 0));
    return n >= 10 ? `$${Math.round(n).toLocaleString("en-US")}` : `$${n.toFixed(2)}`;
  }

  function flashTick(el, numVal, key) {
    if (!el || !Number.isFinite(numVal)) return;
    const prev = prevTicks[key];
    prevTicks[key] = numVal;
    if (prev === undefined || Math.abs(numVal - prev) < 1e-9) return;
    const cls = numVal > prev ? "tick-up" : "tick-down";
    el.classList.remove("tick-up", "tick-down");
    void el.offsetWidth;
    el.classList.add(cls);
  }

  function playHudChime(freq = 660, duration = 0.07, type = "sine") {
    if (!sfxEnabled) return;
    try {
      if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(freq * 1.24, audioCtx.currentTime + duration);
      gain.gain.setValueAtTime(0.04, audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start();
      osc.stop(audioCtx.currentTime + duration);
    } catch (_) {}
  }

  function fmtUSD(v, showSign = false) {
    const n = Number(v || 0);
    const sign = showSign ? (n >= 0 ? "+" : "-") : n < 0 ? "-" : "";
    return `${sign}$${Math.abs(n).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  }

  function fmtPrice(v, digits = 2) {
    const n = Number(v || 0);
    return n.toLocaleString("en-US", {
      minimumFractionDigits: Math.min(5, Math.max(2, digits)),
      maximumFractionDigits: Math.min(5, Math.max(2, digits)),
    });
  }

  function showToast(msg, kind = "info") {
    const wrap = $("hud-toast-wrap");
    if (!wrap) return;
    const el = document.createElement("div");
    el.className = `hud-toast ${kind}`;
    el.textContent = msg;
    wrap.appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transition = "opacity 0.25s ease";
      setTimeout(() => el.remove(), 260);
    }, 3200);
  }

  function setupHiDPI(canvas) {
    if (!canvas) return null;
    const rect = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(10, Math.floor(rect.width || canvas.clientWidth || 300));
    const h = Math.max(10, Math.floor(rect.height || parseInt(canvas.getAttribute("height") || "80", 10)));
    if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
      canvas.width = w * dpr;
      canvas.height = h * dpr;
    }
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx, w, h };
  }

  // ===== SUBTLE OBSIDIAN AMBIENT PARTICLE FIELD =====
  const bgParticles = Array.from({ length: 34 }, () => ({
    x: Math.random(),
    y: Math.random(),
    vx: (Math.random() - 0.5) * 0.00018,
    vy: (Math.random() - 0.5) * 0.00014,
    r: 0.8 + Math.random() * 1.3,
    hue: Math.random() > 0.45 ? "45,212,191" : Math.random() > 0.5 ? "139,92,246" : "16,216,139",
  }));

  function animateAmbientBackground() {
    const canvas = $("bg-cyber-canvas");
    if (canvas) {
      const w = window.innerWidth;
      const h = window.innerHeight;
      if (canvas.width !== w || canvas.height !== h) {
        canvas.width = w;
        canvas.height = h;
      }
      const ctx = canvas.getContext("2d");
      ctx.clearRect(0, 0, w, h);

      bgParticles.forEach((p) => {
        p.x = (p.x + p.vx + 1) % 1;
        p.y = (p.y + p.vy + 1) % 1;
        ctx.beginPath();
        ctx.arc(p.x * w, p.y * h, p.r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(${p.hue}, 0.65)`;
        ctx.fill();
      });

      for (let i = 0; i < bgParticles.length; i++) {
        for (let j = i + 1; j < bgParticles.length; j++) {
          const dx = (bgParticles[i].x - bgParticles[j].x) * w;
          const dy = (bgParticles[i].y - bgParticles[j].y) * h;
          const d2 = dx * dx + dy * dy;
          if (d2 < 16000) {
            ctx.beginPath();
            ctx.moveTo(bgParticles[i].x * w, bgParticles[i].y * h);
            ctx.lineTo(bgParticles[j].x * w, bgParticles[j].y * h);
            ctx.strokeStyle = `rgba(45, 212, 191, ${(1 - d2 / 16000) * 0.14})`;
            ctx.lineWidth = 0.8;
            ctx.stroke();
          }
        }
      }
    }
    requestAnimationFrame(animateAmbientBackground);
  }

  // ===== 6-NODE TRADING BLOCK PIPELINE + AI CHAIN-OF-THOUGHT =====
  function renderTradingBlocks(blocks, rationale) {
    const row = $("trading-blocks-row");
    if (row && blocks && blocks.length) {
      const alphaFull = String(latestState?.alpha_meta?.alpha_name || "").replace(/_/g, " ");
      row.innerHTML = blocks
        .map((b) => {
          const fullTitle = lang === "zh" ? b.title_zh : b.title_en;
          const title = (TB_SHORT[b.id] && TB_SHORT[b.id][lang]) || fullTitle;
          const val = b.id === "alpha" && alphaFull ? alphaFull : b.val;
          const toggleHtml = b.toggleable
            ? `<button class="tb-toggle ${b.enabled ? "" : "off"}" onclick="window.__toggleBlock('${b.id}', ${!b.enabled})">${b.enabled ? "ON" : "OFF"}</button>`
            : "";
          return `
            <div class="tblock ${b.status}" data-bid="${b.id}">
              <div class="tb-top">
                <span class="tb-title" title="${b.step} · ${fullTitle}">${b.step} · ${title}</span>
                <div class="tb-top-right">
                  ${toggleHtml}
                  <span class="tb-state ${b.status}">${b.status}</span>
                </div>
              </div>
              <div class="tb-val" title="${val}">${val}</div>
              <div class="tb-sub" title="${b.sub}">${b.sub}</div>
            </div>`;
        })
        .join("");
    }
    if (rationale && $("ai-cot-text")) {
      $("ai-cot-text").textContent = lang === "zh" ? rationale.zh : rationale.en;
    }
  }

  window.__toggleBlock = async (blockId, enabled) => {
    playHudChime(enabled ? 760 : 420, 0.08);
    const r = await fetch("/api/blocks/toggle", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ block_id: blockId, enabled }),
    });
    if (r.ok) {
      showToast(
        lang === "zh"
          ? `Trading Block [${blockId.toUpperCase()}] 已切换为 ${enabled ? "开启" : "关闭"}`
          : `Trading Block [${blockId.toUpperCase()}] -> ${enabled ? "ENABLED" : "DISABLED"}`,
        enabled ? "info" : "warn"
      );
    }
  };

  window.__sniperExecute = async (sym, side) => {
    const isLive = latestState?.header?.mode === "live";
    if (!isLive) {
      playHudChime(340, 0.1);
      showToast(
        lang === "zh"
          ? `当前为只读监控模式：请先点击顶栏「实盘自动」确认解锁后再执行 ${sym} 实盘订单`
          : `Monitor mode active: Arm LIVE AUTO-TRADE in the header first to execute ${sym}`,
        "warn"
      );
      $("modal-live-confirm").classList.remove("hidden");
      return;
    }
    playHudChime(880, 0.1);
    const resp = await fetch("/api/trade/sniper-execute", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ symbol: sym, side, confirm_live: true }),
    });
    const d = await resp.json();
    if (d.ok) {
      showToast(`⚡ MT5 LIVE ${side.toUpperCase()} ${sym} EXECUTED`, "info");
    } else {
      showToast(`🛡 GUARD VETO: ${d.error || "Order rejected"}`, "err");
    }
  };

  // ===== SMALL-ACCOUNT COMPOUNDING ENGINE & KILLZONE SHIELD =====
  function renderCompounding(comp, sess, shield) {
    if (!comp) return;
    $("comp-stage-lbl").textContent = lang === "zh" ? comp.stage_zh : comp.stage_en;
    const gearEl = $("comp-gear-badge");
    gearEl.textContent = lang === "zh" ? comp.gear_zh : comp.gear_en;
    gearEl.className = `gear-badge ${comp.gear === "HALT" ? "halt" : comp.gear === "DEFENSE" ? "defense" : ""}`;
    $("comp-progress-fill").style.width = `${Math.max(4, Math.min(100, comp.progress_pct))}%`;
    $("comp-cur-eq").textContent = fmtUSD(comp.base_equity_usd);
    $("comp-pct").textContent = `${comp.progress_pct}%`;
    $("comp-next-target").textContent = `→ $${Number(comp.next_milestone_usd || 1000).toLocaleString("en-US")}`;
    $("comp-risk-usd").textContent = `${comp.effective_risk_pct}% (${fmtUSD(comp.risk_per_trade_usd)})`;
    $("comp-floor-usd").textContent = fmtUSD(comp.protected_floor_usd);
    $("comp-proj-usd").textContent = fmtUSD(comp.projected_30t_usd);

    const ringArc = $("comp-ring-arc");
    if (ringArc) {
      const circ = 289.0;
      const pct = Math.max(0, Math.min(100, Number(comp.progress_pct || 0)));
      ringArc.setAttribute("stroke-dashoffset", String((circ * (1 - pct / 100)).toFixed(1)));
    }
    const ringEq = $("comp-ring-eq");
    if (ringEq) ringEq.textContent = `$${Math.round(Number(comp.base_equity_usd || 0))}`;
    const ringPct = $("comp-ring-pct");
    if (ringPct) ringPct.textContent = `${comp.progress_pct}%`;

    document.querySelectorAll("#profile-pills .prof-pill[data-prof]").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-prof") === comp.profile);
    });

    if (sess && sess.sessions) {
      const sMap = {};
      sess.sessions.forEach((s) => { sMap[s.id] = s; });
      const setS = (elId, item) => {
        const el = $(elId);
        if (!el || !item) return;
        el.textContent = lang === "zh" ? item.zh : item.en;
        el.className = `sess-chip ${item.active ? "live" : ""}`;
      };
      setS("sess-pill-asia", sMap.ASIA);
      setS("sess-pill-ldn", sMap.LDN);
      setS("sess-pill-ny", sMap.NY);
    }

    if (shield) {
      const sb = $("btn-news-shield");
      sb.textContent = shield.enabled ? T("btn_shield_on") : T("btn_shield_off");
      sb.className = `prof-pill shield-btn ${shield.enabled ? "shield-on" : "shield-off"}`;
      const sc = $("shield-status-chip");
      sc.textContent = lang === "zh" ? shield.reason_zh.split("·")[0].trim() : shield.severity;
      sc.className = `sess-chip ${shield.blocked ? "shield-block" : "shield-clear"}`;
    }

    const pr = setupHiDPI($("canvas-compound-proj"));
    if (pr && comp.projection) {
      const { ctx, w, h } = pr;
      ctx.clearRect(0, 0, w, h);
      const cons = comp.projection.conservative || [];
      const base = comp.projection.baseline || [];
      const opt = comp.projection.optimistic || [];
      if (base.length < 2) return;
      const minV = Math.min(...cons, ...base) * 0.98;
      const maxV = Math.max(...opt, ...base) * 1.02;
      const span = Math.max(maxV - minV, 1);
      const mapY = (v) => h - 10 - ((v - minV) / span) * (h - 18);

      ctx.beginPath();
      opt.forEach((v, i) => {
        const x = (i / (opt.length - 1)) * (w - 8) + 4;
        if (i === 0) ctx.moveTo(x, mapY(v));
        else ctx.lineTo(x, mapY(v));
      });
      for (let i = cons.length - 1; i >= 0; i--) {
        const x = (i / (cons.length - 1)) * (w - 8) + 4;
        ctx.lineTo(x, mapY(cons[i]));
      }
      ctx.closePath();
      const grad = ctx.createLinearGradient(0, 0, 0, h);
      grad.addColorStop(0, "rgba(16, 216, 139, 0.22)");
      grad.addColorStop(1, "rgba(45, 212, 191, 0.02)");
      ctx.fillStyle = grad;
      ctx.fill();

      [
        { arr: cons, color: "rgba(148, 163, 184, 0.55)", lw: 1.1 },
        { arr: base, color: PAL.accent, lw: 2.0 },
        { arr: opt, color: PAL.emerald, lw: 1.4 },
      ].forEach((curve) => {
        ctx.beginPath();
        curve.arr.forEach((v, i) => {
          const x = (i / (curve.arr.length - 1)) * (w - 8) + 4;
          const y = mapY(v);
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        });
        ctx.strokeStyle = curve.color;
        ctx.lineWidth = curve.lw;
        ctx.stroke();
      });

      const nextM = Number(comp.next_milestone_usd || 0);
      if (nextM > minV && nextM < maxV) {
        const ym = mapY(nextM);
        ctx.setLineDash([3, 3]);
        ctx.strokeStyle = "rgba(245, 158, 11, 0.65)";
        ctx.beginPath();
        ctx.moveTo(4, ym);
        ctx.lineTo(w - 4, ym);
        ctx.stroke();
        ctx.setLineDash([]);
      }
    }
  }

  function applyLanguage() {
    document.documentElement.lang = lang === "zh" ? "zh-CN" : "en";
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const k = el.getAttribute("data-i18n");
      const val = T(k);
      if (typeof val === "string") el.textContent = val;
    });
    $("btn-lang-toggle").textContent = T("btn_lang");
    $("pairs-search-input").placeholder = T("pairs_search_ph");
    const m = T("marquee");
    $("bottom-marquee-inner").innerHTML = `<span>${m}</span><span>${m}</span>`;
    if (latestState) applyState(latestState);
    if (latestAiData) renderAiPanels(latestAiData);
    renderIctHud(latestTvIct);
    renderKrIctChip(latestKrIct);
    renderKronosPanel(KR.latest || { symbol: krSymbol(), timeframe: KR.tf, has_data: false });
    renderKronosBacktest(KR.backtest);
    if (KR.status) renderKronosStatus();
    else if (KR.backendOk === false) $("kr-model-pill").textContent = T("kr_offline");
    if (symbolsCatalogCache && !$("modal-pairs").classList.contains("hidden")) {
      renderPairsModal();
    }
  }

  // ===== ICT SMART MONEY CONCEPTS (NATIVE LIGHTWEIGHT CHARTS PRIMITIVE) =====
  let tvIctPrimitive = null;
  let krIctPrimitive = null;
  let latestTvIct = null;
  let latestKrIct = null;

  const ictCfg = (() => {
    const def = { master: true, fvg: true, ob: true, bos: true, liq: true, ote: true, kronos: true };
    try {
      const saved = JSON.parse(localStorage.getItem("grok_ict_layers") || "null");
      if (saved && typeof saved === "object") return { ...def, ...saved };
    } catch (_) {}
    return def;
  })();

  function saveIctCfg() {
    try { localStorage.setItem("grok_ict_layers", JSON.stringify(ictCfg)); } catch (_) {}
  }

  class IctSmcPrimitive {
    constructor(opts = {}) {
      this._isKronos = Boolean(opts.isKronos);
      this._ict = null;
      this._barTimes = [];
      this._enabled = true;
      this._layers = { fvg: true, ob: true, bos: true, liq: true, ote: true };
      this._chart = null;
      this._series = null;
      this._reqUpdate = null;
      this._pendingPills = [];
      this._bottomView = {
        zOrder: () => "bottom",
        renderer: () => ({ draw: (target) => this._drawLayer(target, "bottom") }),
      };
      this._topView = {
        zOrder: () => "top",
        renderer: () => ({ draw: (target) => this._drawLayer(target, "top") }),
      };
    }

    attached({ chart, series, requestUpdate }) {
      this._chart = chart;
      this._series = series;
      this._reqUpdate = requestUpdate;
    }

    detached() {
      this._chart = null;
      this._series = null;
      this._reqUpdate = null;
    }

    updateAllViews() {}

    paneViews() {
      return [this._bottomView, this._topView];
    }

    setData(ict, bars, enabled, layers) {
      this._ict = ict && ict.ok !== false ? ict : null;
      this._barTimes = Array.isArray(bars)
        ? bars.map((b) => Number(b.time ?? b.ts)).filter(Number.isFinite)
        : [];
      this._enabled = Boolean(enabled);
      if (layers) this._layers = { ...this._layers, ...layers };
      if (this._reqUpdate) this._reqUpdate();
    }

    setVisibility(enabled, layers) {
      this._enabled = Boolean(enabled);
      if (layers) this._layers = { ...this._layers, ...layers };
      if (this._reqUpdate) this._reqUpdate();
    }

    _tsToX(ts) {
      if (!this._chart || !this._barTimes.length || ts === null || ts === undefined) return null;
      const t = Number(ts);
      if (!Number.isFinite(t)) return null;
      const arr = this._barTimes;
      let lo = 0;
      let hi = arr.length - 1;
      let idx = 0;
      if (t <= arr[0]) idx = 0;
      else if (t >= arr[hi]) idx = hi;
      else {
        while (lo <= hi) {
          const mid = (lo + hi) >> 1;
          if (arr[mid] === t) { idx = mid; break; }
          if (arr[mid] < t) lo = mid + 1;
          else hi = mid - 1;
        }
        if (arr[idx] !== t) {
          const a = Math.max(0, hi);
          const b = Math.min(arr.length - 1, lo);
          idx = Math.abs(arr[a] - t) <= Math.abs(arr[b] - t) ? a : b;
        }
      }
      const x = this._chart.timeScale().logicalToCoordinate(idx);
      return Number.isFinite(x) ? x : null;
    }

    _rightEdgeX(paneW) {
      if (!this._barTimes.length) return paneW - 4;
      const lastX = this._tsToX(this._barTimes[this._barTimes.length - 1]);
      if (lastX === null) return paneW - 4;
      // On Kronos chart, stop active ICT zones cleanly at NOW so the 100-stick forecast fan stays unobstructed
      if (this._isKronos) return Math.min(paneW - 2, lastX);
      return Math.min(paneW - 2, Math.max(lastX + 36, Math.min(paneW - 2, lastX + 48)));
    }

    _drawPill(ctx, x, y, text, fg, bg, border, align, usedBoxes, paneW, paneH) {
      ctx.font = "700 9px 'JetBrains Mono', monospace";
      const tw = ctx.measureText(text).width;
      const bw = tw + 8;
      const bh = 13;
      let bx = align === "right" ? x - bw : align === "center" ? x - bw / 2 : x;
      let by = y - bh / 2;
      bx = Math.max(2, Math.min(paneW - bw - 2, bx));
      by = Math.max(2, Math.min(paneH - bh - 2, by));
      for (const u of usedBoxes) {
        if (bx < u.x + u.w + 2 && bx + bw + 2 > u.x && by < u.y + u.h + 2 && by + bh + 2 > u.y) {
          return false;
        }
      }
      usedBoxes.push({ x: bx, y: by, w: bw, h: bh });
      ctx.save();
      ctx.fillStyle = bg;
      ctx.strokeStyle = border;
      ctx.lineWidth = 1;
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(bx, by, bw, bh, 3);
      else ctx.rect(bx, by, bw, bh);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = fg;
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      ctx.fillText(text, bx + 4, by + bh / 2 + 0.5);
      ctx.restore();
      return true;
    }

    _drawLayer(target, layer) {
      if (!this._enabled || !this._ict || !this._chart || !this._series || !this._barTimes.length) return;
      target.useMediaCoordinateSpace(({ context: ctx, mediaSize }) => {
        const paneW = mediaSize.width;
        const paneH = mediaSize.height;
        if (paneW < 20 || paneH < 20) return;
        const maxRight = this._rightEdgeX(paneW);
        if (maxRight <= 0) return;

        const p2y = (p) => {
          const y = this._series.priceToCoordinate(Number(p));
          return Number.isFinite(y) ? y : null;
        };
        const usedBoxes = [];
        const ict = this._ict;
        const L = this._layers;

        if (layer === "bottom") {
          this._pendingPills = [];
          // 1. Dealing Range EQ 50% & OTE (0.618 - 0.786)
          const dr = ict.dealing_range;
          if (L.ote && dr && Number.isFinite(Number(dr.equilibrium))) {
            const sxRaw = this._tsToX(dr.start_ts);
            const sx = sxRaw === null ? 0 : Math.max(0, Math.min(maxRight - 8, sxRaw));
            const ex = maxRight;
            if (ex - sx > 12) {
              const yOteTop = p2y(dr.ote_top);
              const yOteBot = p2y(dr.ote_bottom);
              if (yOteTop !== null && yOteBot !== null) {
                const topY = Math.min(yOteTop, yOteBot);
                const h = Math.abs(yOteBot - yOteTop);
                if (topY + h > 0 && topY < paneH && h >= 2) {
                  ctx.save();
                  ctx.fillStyle = "rgba(139, 92, 246, 0.085)";
                  ctx.fillRect(sx, topY, ex - sx, h);
                  ctx.strokeStyle = "rgba(139, 92, 246, 0.36)";
                  ctx.lineWidth = 1;
                  ctx.setLineDash([4, 3]);
                  ctx.beginPath();
                  ctx.moveTo(sx, topY);
                  ctx.lineTo(ex, topY);
                  ctx.moveTo(sx, topY + h);
                  ctx.lineTo(ex, topY + h);
                  ctx.stroke();
                  ctx.restore();
                  if (h >= 12) {
                    this._pendingPills.push({ prio: 6, x: ex - 4, y: topY + h / 2, text: "OTE", fg: "#c4b5fd", bg: "rgba(12, 16, 23, 0.86)", bd: "rgba(139, 92, 246, 0.45)", align: "right" });
                  }
                }
              }
              const yEq = p2y(dr.equilibrium);
              if (yEq !== null && yEq > 4 && yEq < paneH - 4) {
                ctx.save();
                ctx.strokeStyle = "rgba(148, 163, 184, 0.36)";
                ctx.lineWidth = 1;
                ctx.setLineDash([3, 4]);
                ctx.beginPath();
                ctx.moveTo(sx, yEq);
                ctx.lineTo(ex, yEq);
                ctx.stroke();
                ctx.restore();
                this._pendingPills.push({ prio: 6, x: ex - 4, y: yEq, text: "EQ 50%", fg: "#94a3b8", bg: "rgba(12, 16, 23, 0.86)", bd: "rgba(148, 163, 184, 0.35)", align: "right" });
              }
            }
          }

          // 2. Order Blocks (OB)
          if (L.ob && Array.isArray(ict.order_blocks)) {
            for (const ob of ict.order_blocks) {
              const y1 = p2y(ob.top);
              const y2 = p2y(ob.bottom);
              if (y1 === null || y2 === null) continue;
              const topY = Math.min(y1, y2);
              const h = Math.max(2, Math.abs(y2 - y1));
              if (topY + h < 0 || topY > paneH) continue;
              const x1Raw = this._tsToX(ob.start_ts);
              const x2Raw = ob.mitigated && ob.end_ts ? this._tsToX(ob.end_ts) : maxRight;
              if (x1Raw === null || x2Raw === null) continue;
              const x1 = Math.max(0, x1Raw);
              const x2 = Math.min(maxRight, x2Raw);
              if (x2 - x1 < 4) continue;

              const isBull = ob.side === "bull";
              const mit = Boolean(ob.mitigated);
              ctx.save();
              ctx.fillStyle = isBull
                ? mit ? "rgba(16, 216, 139, 0.04)" : "rgba(16, 216, 139, 0.12)"
                : mit ? "rgba(244, 63, 94, 0.04)" : "rgba(244, 63, 94, 0.12)";
              ctx.fillRect(x1, topY, x2 - x1, h);
              ctx.strokeStyle = isBull
                ? mit ? "rgba(16, 216, 139, 0.22)" : "rgba(16, 216, 139, 0.48)"
                : mit ? "rgba(244, 63, 94, 0.22)" : "rgba(244, 63, 94, 0.48)";
              ctx.lineWidth = 1;
              if (mit) ctx.setLineDash([2, 3]);
              ctx.strokeRect(x1 + 0.5, topY + 0.5, x2 - x1 - 1, h - 1);
              if (!mit) {
                ctx.fillStyle = isBull ? PAL.emerald : PAL.coral;
                ctx.fillRect(x1, topY, 2.5, h);
              }
              ctx.restore();
              if (!mit && h >= 10) {
                this._pendingPills.push({
                  prio: 4,
                  x: x2 - 4,
                  y: topY + h / 2,
                  text: isBull ? "+OB" : "-OB",
                  fg: isBull ? PAL.emerald : PAL.coral,
                  bg: "rgba(12, 16, 23, 0.88)",
                  bd: isBull ? "rgba(16, 216, 139, 0.45)" : "rgba(244, 63, 94, 0.45)",
                  align: "right",
                });
              }
            }
          }

          // 3. Fair Value Gaps & Inversion FVGs (FVG / IFVG)
          if (L.fvg && Array.isArray(ict.fvgs)) {
            for (const fvg of ict.fvgs) {
              const y1 = p2y(fvg.top);
              const y2 = p2y(fvg.bottom);
              if (y1 === null || y2 === null) continue;
              const topY = Math.min(y1, y2);
              const h = Math.max(2, Math.abs(y2 - y1));
              if (topY + h < 0 || topY > paneH) continue;
              const x1Raw = this._tsToX(fvg.start_ts);
              const x2Raw = fvg.mitigated && fvg.end_ts ? this._tsToX(fvg.end_ts) : maxRight;
              if (x1Raw === null || x2Raw === null) continue;
              const x1 = Math.max(0, x1Raw);
              const x2 = Math.min(maxRight, x2Raw);
              if (x2 - x1 < 4) continue;

              const isBull = fvg.side === "bull";
              const isIfvg = Boolean(fvg.is_ifvg);
              const mit = Boolean(fvg.mitigated);
              ctx.save();
              ctx.fillStyle = isIfvg
                ? mit ? "rgba(139, 92, 246, 0.05)" : "rgba(139, 92, 246, 0.14)"
                : isBull
                  ? mit ? "rgba(45, 212, 191, 0.04)" : "rgba(45, 212, 191, 0.13)"
                  : mit ? "rgba(244, 63, 94, 0.04)" : "rgba(244, 63, 94, 0.11)";
              ctx.fillRect(x1, topY, x2 - x1, h);

              ctx.strokeStyle = isIfvg
                ? "rgba(139, 92, 246, 0.62)"
                : isBull
                  ? mit ? "rgba(45, 212, 191, 0.22)" : "rgba(45, 212, 191, 0.48)"
                  : mit ? "rgba(244, 63, 94, 0.22)" : "rgba(244, 63, 94, 0.44)";
              ctx.lineWidth = 1;
              if (mit) ctx.setLineDash([2, 3]);
              ctx.strokeRect(x1 + 0.5, topY + 0.5, x2 - x1 - 1, h - 1);

              // Consequent Encroachment (CE 50%) midline
              const yCe = p2y(fvg.ce_mid);
              if (!mit && yCe !== null && h >= 7) {
                ctx.beginPath();
                ctx.setLineDash([2, 3]);
                ctx.strokeStyle = isIfvg
                  ? "rgba(196, 181, 253, 0.55)"
                  : isBull ? "rgba(45, 212, 191, 0.52)" : "rgba(244, 63, 94, 0.48)";
                ctx.moveTo(x1, yCe);
                ctx.lineTo(x2, yCe);
                ctx.stroke();
              }
              ctx.restore();

              if (!mit && h >= 9) {
                const tag = isIfvg ? (isBull ? "+IFVG" : "-IFVG") : isBull ? "+FVG" : "-FVG";
                const fg = isIfvg ? "#c4b5fd" : isBull ? PAL.accent : PAL.coral;
                const bd = isIfvg ? "rgba(139, 92, 246, 0.55)" : isBull ? "rgba(45, 212, 191, 0.45)" : "rgba(244, 63, 94, 0.45)";
                this._pendingPills.push({ prio: 5, x: x2 - 4, y: topY + h / 2, text: tag, fg, bg: "rgba(12, 16, 23, 0.88)", bd, align: "right" });
              }
            }
          }
          return;
        }

        // TOP LAYER: Market Structure (BOS / CHoCH) + Liquidity Pools (BSL/SSL) + Sweeps
        if (L.bos && Array.isArray(ict.structures)) {
          for (const st of ict.structures) {
            const y = p2y(st.price);
            if (y === null || y < 4 || y > paneH - 4) continue;
            const x1Raw = this._tsToX(st.pivot_ts);
            const x2Raw = this._tsToX(st.break_ts);
            if (x1Raw === null || x2Raw === null) continue;
            const x1 = Math.max(0, Math.min(paneW, x1Raw));
            const x2 = Math.max(0, Math.min(maxRight, x2Raw));
            if (x2 <= 2 || x1 >= maxRight || x2 - x1 < 6) continue;

            const isBull = st.side === "bull";
            const isChoch = st.type === "CHoCH";
            const stroke = isChoch ? (isBull ? "#38bdf8" : PAL.amber) : isBull ? PAL.emerald : PAL.coral;
            ctx.save();
            ctx.strokeStyle = stroke;
            ctx.lineWidth = isChoch ? 1.4 : 1.1;
            if (isChoch) ctx.setLineDash([4, 3]);
            ctx.beginPath();
            ctx.moveTo(x1, y);
            ctx.lineTo(x2, y);
            ctx.stroke();
            ctx.restore();

            const mx = (x1 + x2) / 2;
            const ly = isBull ? y - 8 : y + 8;
            this._drawPill(ctx, mx, ly, st.type, stroke, "rgba(12, 16, 23, 0.88)", stroke, "center", usedBoxes, paneW, paneH);
          }
        }

        if (L.liq && Array.isArray(ict.liquidity_pools)) {
          for (const lp of ict.liquidity_pools) {
            const y = p2y(lp.price);
            if (y === null || y < 4 || y > paneH - 4) continue;
            const x1Raw = this._tsToX(lp.start_ts);
            const x2Raw = lp.swept && lp.end_ts ? this._tsToX(lp.end_ts) : maxRight;
            if (x1Raw === null || x2Raw === null) continue;
            const x1 = Math.max(0, x1Raw);
            const x2 = Math.min(maxRight, x2Raw);
            if (x2 - x1 < 8) continue;

            const isBsl = lp.type === "BSL";
            const col = isBsl ? PAL.amber : PAL.sky;
            ctx.save();
            ctx.strokeStyle = lp.swept ? "rgba(148, 163, 184, 0.35)" : col;
            ctx.lineWidth = 1.1;
            ctx.setLineDash([2, 3]);
            ctx.beginPath();
            ctx.moveTo(x1, y);
            ctx.lineTo(x2, y);
            ctx.stroke();
            ctx.restore();

            if (!lp.swept) {
              const lbl = lp.is_equal ? (isBsl ? "$$ EQH" : "$$ EQL") : isBsl ? "$$ BSL" : "$$ SSL";
              const ly = isBsl ? y - 7 : y + 7;
              this._drawPill(ctx, x2 - 4, ly, lbl, col, "rgba(12, 16, 23, 0.88)", col, "right", usedBoxes, paneW, paneH);
            }
          }
        }

        if (L.liq && Array.isArray(ict.sweeps)) {
          for (const sw of ict.sweeps) {
            const x = this._tsToX(sw.ts);
            const y = p2y(sw.wick_price);
            if (x === null || y === null || x < 4 || x > maxRight - 2 || y < 4 || y > paneH - 4) continue;
            const isBsl = sw.side === "BSL";
            const col = isBsl ? PAL.amber : PAL.sky;
            const cy = isBsl ? y - 6 : y + 6;
            ctx.save();
            ctx.strokeStyle = col;
            ctx.lineWidth = 1.5;
            ctx.beginPath();
            ctx.moveTo(x - 3, cy - 3);
            ctx.lineTo(x + 3, cy + 3);
            ctx.moveTo(x + 3, cy - 3);
            ctx.lineTo(x - 3, cy + 3);
            ctx.stroke();
            ctx.restore();
            this._drawPill(ctx, x, isBsl ? cy - 10 : cy + 10, "SWEEP", col, "rgba(12, 16, 23, 0.88)", col, "center", usedBoxes, paneW, paneH);
          }
        }

        // Render queued bottom-layer zone pills on top layer with unified collision avoidance
        const queued = (this._pendingPills || []).slice().sort((a, b) => a.prio - b.prio);
        for (const p of queued) {
          this._drawPill(ctx, p.x, p.y, p.text, p.fg, p.bg, p.bd, p.align, usedBoxes, paneW, paneH);
        }
      });
    }
  }

  function renderIctHud(ict) {
    const biasEl = $("ict-bias-pill");
    const zoneEl = $("ict-zone-pill");
    const stEl = $("ict-struct-pill");
    const cntEl = $("ict-counts-pill");
    const nearEl = $("ict-near-pill");
    if (!biasEl) return;
    if (!ict || ict.ok === false || !ict.summary) {
      biasEl.textContent = "ICT: --";
      biasEl.className = "ict-chip";
      zoneEl.textContent = "ZONE: --";
      zoneEl.className = "ict-chip";
      stEl.textContent = "STRUCT: --";
      stEl.className = "ict-chip";
      cntEl.textContent = "FVG -- · OB --";
      nearEl.textContent = "--";
      return;
    }
    const sm = ict.summary;
    const dr = ict.dealing_range || {};
    const bias = sm.bias || "NEUTRAL";
    const biasZh = bias === "BULLISH" ? "多头" : bias === "BEARISH" ? "空头" : "中性";
    biasEl.textContent = lang === "zh" ? `ICT ${biasZh}` : `ICT ${bias}`;
    biasEl.className = `ict-chip ${bias === "BULLISH" ? "bull" : bias === "BEARISH" ? "bear" : ""}`;
    biasEl.title = (lang === "zh" ? sm.summary_zh : sm.summary_en) || "";

    const z = sm.zone || dr.zone || "EQUILIBRIUM";
    const pct = Number(sm.current_pos_pct ?? dr.current_pos_pct ?? 50).toFixed(0);
    const zLbl = lang === "zh"
      ? (z === "PREMIUM" ? `溢价 ${pct}%` : z === "DISCOUNT" ? `折价 ${pct}%` : `均衡 ${pct}%`)
      : `${z === "PREMIUM" ? "PREM" : z === "DISCOUNT" ? "DISC" : "EQ"} ${pct}%`;
    zoneEl.textContent = dr.in_ote ? `${zLbl} · OTE` : zLbl;
    zoneEl.className = `ict-chip ${dr.in_ote ? "ote" : z === "PREMIUM" ? "prem" : z === "DISCOUNT" ? "disc" : ""}`;
    zoneEl.title = dr.equilibrium ? `Range ${dr.range_low}–${dr.range_high} · EQ ${dr.equilibrium} · OTE ${dr.ote_bottom}–${dr.ote_top}` : "";

    const ls = sm.last_structure || "NONE";
    stEl.textContent = ls;
    stEl.className = `ict-chip ${ls.endsWith("BULL") ? "bull" : ls.endsWith("BEAR") ? "bear" : ""}`;

    const fb = Number(sm.active_fvg_bull || 0);
    const fs = Number(sm.active_fvg_bear || 0);
    const ifvg = Number(sm.active_ifvg || 0);
    const obb = Number(sm.active_ob_bull || 0);
    const obs = Number(sm.active_ob_bear || 0);
    cntEl.textContent = `FVG ${fb}B/${fs}S${ifvg ? ` · IFVG ${ifvg}` : ""} · OB ${obb}B/${obs}S`;

    const bits = [];
    if (sm.nearest_fvg) {
      const nf = sm.nearest_fvg;
      bits.push(`${nf.is_ifvg ? "IFVG" : "FVG"} ${Number(nf.dist_atr || 0).toFixed(2)}ATR`);
    }
    if (sm.nearest_liquidity) {
      const nl = sm.nearest_liquidity;
      bits.push(`${nl.is_equal ? (nl.type === "BSL" ? "EQH" : "EQL") : nl.type} ${Number(nl.dist_atr || 0).toFixed(2)}ATR`);
    }
    nearEl.textContent = bits.length ? bits.join(" · ") : `${Number(ict.compute_ms || 0).toFixed(1)}ms`;
    nearEl.title = (lang === "zh" ? sm.summary_zh : sm.summary_en) || "";
  }

  function renderKrIctChip(ict) {
    const el = $("kr-ict-toggle");
    if (!el) return;
    const on = Boolean(ictCfg.master && ictCfg.kronos);
    const sm = ict && ict.ok !== false ? ict.summary : null;
    if (!sm) {
      el.textContent = on ? "ICT: ON" : "ICT: OFF";
      el.className = `kr-ict-chip ${on ? "active" : ""}`;
      el.title = lang === "zh" ? "点击切换 Kronos 图表 ICT 聪明钱叠加层" : "Toggle ICT SMC overlay on Kronos chart";
      return;
    }
    const bias = sm.bias || "NEUTRAL";
    const z = sm.zone === "PREMIUM" ? "PREM" : sm.zone === "DISCOUNT" ? "DISC" : "EQ";
    const pct = Number(sm.current_pos_pct ?? 50).toFixed(0);
    el.textContent = on ? `ICT: ${bias} · ${z} ${pct}%` : "ICT: OFF";
    el.className = `kr-ict-chip ${on ? `active ${bias === "BULLISH" ? "bull" : bias === "BEARISH" ? "bear" : ""}` : ""}`;
    el.title = (lang === "zh" ? sm.summary_zh : sm.summary_en) || "";
  }

  function syncIctPrimitives() {
    const wrap = $("ict-layer-toggles");
    if (wrap) {
      wrap.classList.toggle("disabled", !ictCfg.master);
      wrap.querySelectorAll(".ict-btn").forEach((btn) => {
        const k = btn.getAttribute("data-ict");
        btn.classList.toggle("active", Boolean(ictCfg[k]));
      });
    }
    if (tvIctPrimitive) tvIctPrimitive.setVisibility(ictCfg.master, ictCfg);
    if (krIctPrimitive) krIctPrimitive.setVisibility(ictCfg.master && ictCfg.kronos, ictCfg);
    renderKrIctChip(latestKrIct);
  }

  function bindIctControls() {
    const wrap = $("ict-layer-toggles");
    if (wrap) {
      wrap.querySelectorAll(".ict-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          const k = btn.getAttribute("data-ict");
          ictCfg[k] = !ictCfg[k];
          if (k !== "master" && ictCfg[k] && !ictCfg.master) ictCfg.master = true;
          saveIctCfg();
          syncIctPrimitives();
          playHudChime(ictCfg[k] ? 740 : 460, 0.05);
        });
      });
    }
    const krBtn = $("kr-ict-toggle");
    if (krBtn) {
      krBtn.addEventListener("click", () => {
        if (!ictCfg.master) {
          ictCfg.master = true;
          ictCfg.kronos = true;
        } else {
          ictCfg.kronos = !ictCfg.kronos;
        }
        saveIctCfg();
        syncIctPrimitives();
        playHudChime(ictCfg.kronos ? 740 : 460, 0.05);
      });
    }
    syncIctPrimitives();
  }

  // ===== TRADINGVIEW LIGHTWEIGHT CHARTS (HERO STAGE) =====
  function initLightweightChart() {
    const container = $("tv-chart");
    if (!container || typeof LightweightCharts === "undefined") return;
    tvChart = LightweightCharts.createChart(container, {
      layout: {
        background: { type: "solid", color: PAL.panel },
        textColor: "#8b9bb4",
        fontFamily: '"JetBrains Mono", "SF Mono", Menlo, monospace',
        fontSize: 10,
      },
      grid: {
        vertLines: { color: "rgba(255, 255, 255, 0.035)" },
        horzLines: { color: "rgba(255, 255, 255, 0.035)" },
      },
      crosshair: {
        mode: LightweightCharts.CrosshairMode.Normal,
        vertLine: { color: "rgba(45, 212, 191, 0.35)", width: 1, style: 2, labelBackgroundColor: "#182030" },
        horzLine: { color: "rgba(45, 212, 191, 0.35)", width: 1, style: 2, labelBackgroundColor: "#182030" },
      },
      rightPriceScale: {
        borderColor: "rgba(255, 255, 255, 0.07)",
        scaleMargins: { top: 0.12, bottom: 0.1 },
        entireTextOnly: true,
      },
      timeScale: {
        borderColor: "rgba(255, 255, 255, 0.07)",
        timeVisible: true,
        secondsVisible: false,
        rightOffset: 8,
      },
      width: container.clientWidth || 620,
      height: container.clientHeight || 310,
    });

    candleSeries = tvChart.addCandlestickSeries({
      upColor: PAL.emerald,
      downColor: PAL.coral,
      borderUpColor: PAL.emerald,
      borderDownColor: PAL.coral,
      wickUpColor: PAL.emerald,
      wickDownColor: PAL.coral,
    });

    kalmanSeries = tvChart.addLineSeries({ color: PAL.accent, lineWidth: 1.7, priceLineVisible: false, lastValueVisible: false });
    vwapSeries = tvChart.addLineSeries({ color: PAL.amber, lineWidth: 1.2, lineStyle: 2, priceLineVisible: false, lastValueVisible: false });
    kamaSeries = tvChart.addLineSeries({ color: PAL.purple, lineWidth: 1.2, priceLineVisible: false, lastValueVisible: false });

    if (typeof candleSeries.attachPrimitive === "function") {
      tvIctPrimitive = new IctSmcPrimitive({ isKronos: false });
      candleSeries.attachPrimitive(tvIctPrimitive);
    }

    const ro = new ResizeObserver(() => {
      if (tvChart && container.clientWidth > 20) {
        tvChart.applyOptions({
          width: container.clientWidth,
          height: container.clientHeight || 310,
        });
      }
    });
    ro.observe(container);
    tvChart.timeScale().subscribeVisibleLogicalRangeChange((r) => {
      if (!r || mainProgrammatic || !mainBarCount) return;
      mainPanned = r.to < mainBarCount - 3;
      const b = $("tv-btn-latest");
      if (b) b.classList.toggle("hidden", !mainPanned);
    });
  }

  let mainViewKey = "";
  let mainBarCount = 0;
  let mainLastBar = null;
  let mainLastSym = "";
  let mainProgrammatic = false;
  let mainPanned = false;

  function mainSetLatestView() {
    if (!tvChart || !mainBarCount) return;
    mainProgrammatic = true;
    tvChart.timeScale().setVisibleLogicalRange({ from: Math.max(0, mainBarCount - 180), to: mainBarCount + 8 });
    mainPanned = false;
    const b = document.getElementById("tv-btn-latest");
    if (b) b.classList.add("hidden");
    setTimeout(() => { mainProgrammatic = false; }, 80);
  }

  // Live 1s tick: update the active right-most candle on both TradingView charts from MT5 WS quotes
  function liveTickCharts(hdr) {
    const px = Number(hdr?.focus_price);
    if (!Number.isFinite(px) || px <= 0) return;
    const sym = hdr.focus_symbol;
    if (candleSeries && mainLastBar && sym === mainLastSym && px !== mainLastBar.close) {
      mainLastBar = { ...mainLastBar, close: px, high: Math.max(mainLastBar.high, px), low: Math.min(mainLastBar.low, px) };
      try { candleSeries.update(mainLastBar); } catch (_) {}
    }
    if (typeof KR !== "undefined" && KR.candles && KR.lastBar && sym === KR.lastBarSym && px !== KR.lastBar.close) {
      KR.lastBar = { ...KR.lastBar, close: px, high: Math.max(KR.lastBar.high, px), low: Math.min(KR.lastBar.low, px) };
      try { KR.candles.update(KR.lastBar); } catch (_) {}
    }
  }

  async function refreshCandles(sym = focusSymbol, per = periodOverride) {
    if (!sym) return;
    try {
      const qPer = per && per !== "AUTO" ? `&period=${encodeURIComponent(per)}` : "";
      const resp = await fetch(`/api/candles/${encodeURIComponent(sym)}?limit=800${qPer}`);
      if (!resp.ok) return;
      const data = await resp.json();
      if (Number.isFinite(Number(data.digits))) KR.digitsMap[data.symbol || sym] = Number(data.digits);
      const extra = [];
      if (data.supertrend_level) extra.push(`ST ${fmtPrice(data.supertrend_level, data.digits)}`);
      if (data.chip_peak_level) extra.push(`${lang === "zh" ? "筹码峰" : "POC"} ${fmtPrice(data.chip_peak_level, data.digits)}`);
      $("quant-subtitle").textContent = `${data.symbol} · ${data.period} · MT5 MCP · ${data.history_bars_count ?? (data.candles || []).length} bars${extra.length ? " · " + extra.join(" · ") : ""}`;

      if (candleSeries && data.candles && data.candles.length) {
        const prec = Math.min(5, Math.max(2, Number(data.digits || 2)));
        tvChart.applyOptions({
          timeScale: {
            borderColor: "rgba(255, 255, 255, 0.07)",
            timeVisible: true,
            secondsVisible: Boolean(data.is_subminute),
            rightOffset: 8,
          },
        });
        candleSeries.applyOptions({
          priceFormat: { type: "price", precision: prec, minMove: Number((1 / Math.pow(10, prec)).toFixed(prec)) },
        });
        candleSeries.setData(data.candles);
        kalmanSeries.setData(data.kalman || []);
        vwapSeries.setData(data.vwap || []);
        kamaSeries.setData(data.kama || []);

        const rawMarkers = Array.isArray(data.markers) ? data.markers : [];
        const byTime = new Map();
        rawMarkers.forEach((mk) => {
          const isBuy = String(mk.text || "").toUpperCase().startsWith("BUY") || mk.shape === "arrowUp";
          byTime.set(mk.time, {
            ...mk,
            color: isBuy ? PAL.emerald : PAL.coral,
            text: isBuy ? "B" : "S",
            size: 1,
          });
        });
        const cleanMarkers = Array.from(byTime.values())
          .sort((a, b) => Number(a.time) - Number(b.time))
          .slice(-6);
        candleSeries.setMarkers(cleanMarkers);

        const m = data.micro || {};
        const regEl = $("hud-regime");
        const isTr = m.regime === "TRENDING";
        regEl.textContent = isTr ? T("regime_trend") : T("regime_range");
        regEl.className = `hud-chip ${isTr ? "trend" : "range"}`;
        $("hud-alpha").textContent = `${m.champion_alpha || "--"} · WR ${Number(m.champion_wr || 0).toFixed(1)}% · PF ${Number(m.champion_pf || 0).toFixed(2)}`;
        $("hud-kalz").textContent = `KalZ ${Number(m.kalman_z || 0) >= 0 ? "+" : ""}${Number(m.kalman_z || 0).toFixed(2)}`;
        $("hud-ofi").textContent = `OFI ${Number(m.ofi || 0) >= 0 ? "+" : ""}${Number(m.ofi || 0).toFixed(2)}`;
        $("hud-ker").textContent = `KER ${Number(m.ker || 0).toFixed(2)}`;
        $("hud-chop").textContent = `CHOP ${Number(m.chop || 50).toFixed(0)}`;
        $("hud-rsi2").textContent = `RSI2 ${Number(m.rsi_2 || 50).toFixed(0)}`;

        if (stPriceLine) {
          candleSeries.removePriceLine(stPriceLine);
          stPriceLine = null;
        }
        if (chipPriceLine) {
          candleSeries.removePriceLine(chipPriceLine);
          chipPriceLine = null;
        }
        if (data.supertrend_level) {
          stPriceLine = candleSeries.createPriceLine({
            price: Number(data.supertrend_level),
            color: PAL.emerald,
            lineWidth: 1,
            lineStyle: 2,
            axisLabelVisible: false,
            title: "ST",
          });
        }
        if (data.chip_peak_level) {
          chipPriceLine = candleSeries.createPriceLine({
            price: Number(data.chip_peak_level),
            color: PAL.amber,
            lineWidth: 1,
            lineStyle: 1,
            axisLabelVisible: false,
            title: "POC",
          });
        }
        const nBars = data.candles.length;
        mainBarCount = nBars;
        const lc = data.candles[nBars - 1];
        mainLastBar = { time: lc.time, open: Number(lc.open), high: Number(lc.high), low: Number(lc.low), close: Number(lc.close) };
        mainLastSym = data.symbol || sym;
        const viewKey = `${data.symbol}|${data.period}`;
        if (viewKey !== mainViewKey) {
          // Reset view only on symbol/period change so users can pan back through deep history between refreshes
          mainViewKey = viewKey;
          mainSetLatestView();
        }
        latestTvIct = data.ict && data.ict.ok !== false ? data.ict : null;
        if (tvIctPrimitive) {
          tvIctPrimitive.setData(latestTvIct, data.candles, ictCfg.master, ictCfg);
        }
        renderIctHud(latestTvIct);
      }
      drawVolumeProfile(data.volume_profile || []);
    } catch (e) {
      console.error("Candle fetch error", e);
    }
  }

  function drawVolumeProfile(bins) {
    const res = setupHiDPI($("canvas-vol-profile"));
    if (!res) return;
    const { ctx, w, h } = res;
    ctx.clearRect(0, 0, w, h);
    if (!bins.length) return;
    const rowH = h / bins.length;
    bins.forEach((b, i) => {
      const y = h - (i + 1) * rowH;
      const bw = (Math.max(4, b.pct) / 100) * (w - 6);
      ctx.fillStyle = b.pct > 72 ? "rgba(45, 212, 191, 0.72)" : "rgba(139, 92, 246, 0.36)";
      ctx.fillRect(w - bw - 2, y + 1, bw, Math.max(2, rowH - 2));
    });
  }

  // ===== SYMBOL TABS BAR =====
  function renderSymbolTabs(hdr) {
    if (!hdr || !hdr.active_symbols) return;
    const syms = hdr.active_symbols;
    const periods = hdr.symbol_periods || {};
    const tunedSet = new Set(hdr.tuned_symbols || ["XAUUSDz", "USTECz", "BTCUSDz"]);
    $("sym-tabs").innerHTML = syms
      .map((s) => {
        const active = s === focusSymbol ? "active" : "";
        const tf = periods[s] || "M5";
        const star = tunedSet.has(s) ? `<span class="tuned-star" title="${lang === "zh" ? "Walk-Forward 专项调优品种" : "Walk-Forward Tuned Profile"}">★</span>` : "";
        return `<button class="sym-tab ${active}" data-sym="${s}">${s}${star}<span class="tab-tf">${tf}</span></button>`;
      })
      .join("");
    $("sym-tabs").querySelectorAll(".sym-tab").forEach((btn) => {
      btn.addEventListener("click", () => switchFocusSymbol(btn.getAttribute("data-sym")));
    });
  }

  async function switchFocusSymbol(sym, per = periodOverride) {
    if (!sym) return;
    focusSymbol = sym;
    lastCandleFetch = Date.now();
    await fetch("/api/symbols/focus", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ symbol: sym, period: per }),
    });
    await refreshCandles(sym, per);
    loadAiAnalysis(sym, false);
  }

  // ===== ONE-PAGE AI MULTI-HORIZON ANALYST & LIVE POSITION ADVISOR =====
  async function loadAiAnalysis(sym = focusSymbol, force = false) {
    const target = sym || focusSymbol || "USTECz";
    const btn = $("btn-ai-refresh");
    if (btn && force) btn.textContent = lang === "zh" ? "分析中..." : "Running...";
    try {
      const r = await fetch(`/api/ai/analysis?symbol=${encodeURIComponent(target)}&force=${force ? "true" : "false"}`);
      if (!r.ok) return;
      latestAiData = await r.json();
      lastAiFetch = Date.now();
      renderAiPanels(latestAiData);
    } catch (e) {
      console.error("AI analysis error", e);
    } finally {
      if (btn) btn.textContent = T("btn_ai_refresh");
    }
  }

  function renderAiPanels(data) {
    if (!data || !data.market) return;
    const m = data.market;
    const pa = data.positions_advisor || { positions: [] };
    const dig = m.digits || 2;
    const comp = m.composite || {};

    if ($("ai-sym-hdr")) $("ai-sym-hdr").textContent = `${m.symbol} · ${fmtPrice(m.price, dig)} · M5 / H1 · ${m.generated_at}`;
    const pill = $("ai-comp-pill");
    if (pill) {
      pill.textContent = `${comp.bias} · ${lang === "zh" ? "多" : "B"} ${comp.bull_prob}% / ${lang === "zh" ? "空" : "S"} ${comp.bear_prob}%`;
      pill.className = `ai-pill mono ${comp.bias === "BULL" ? "bull" : comp.bias === "BEAR" ? "bear" : ""}`;
    }
    if ($("ai-narrative-box")) $("ai-narrative-box").textContent = lang === "zh" ? m.narrative.zh : m.narrative.en;

    const drawProb = (elId, lbl, tf) => {
      const el = $(elId);
      if (!el || !tf) return;
      el.innerHTML = `
        <div class="ai-kv">
          <strong>${lbl}</strong>
          <span class="mono ${tf.bias === "BULL" ? "emerald" : tf.bias === "BEAR" ? "coral" : "amber"}" title="${tf.bias} · ${tf.regime}">${tf.bias} · ${tf.regime}</span>
        </div>
        <div class="ai-prob-row">
          <span class="emerald">${lang === "zh" ? "看多" : "BULL"} ${tf.bull_prob}%</span>
          <span class="dim">${tf.neutral_prob}%</span>
          <span class="coral">${lang === "zh" ? "看空" : "BEAR"} ${tf.bear_prob}%</span>
        </div>
        <div class="ai-prob-bar">
          <div class="apb-bull" style="width:${tf.bull_prob}%"></div>
          <div class="apb-neut" style="width:${tf.neutral_prob}%"></div>
          <div class="apb-bear" style="width:${tf.bear_prob}%"></div>
        </div>
        <div class="ai-metric-grid mono">
          <div><span>KalZ</span><strong>${tf.kalman_z >= 0 ? "+" : ""}${tf.kalman_z}σ</strong></div>
          <div><span>OFI</span><strong>${tf.ofi >= 0 ? "+" : ""}${tf.ofi}</strong></div>
          <div><span>ADX</span><strong>${tf.adx}</strong></div>
          <div><span>RSI</span><strong>${tf.rsi_14}</strong></div>
        </div>`;
    };
    drawProb("ai-prob-short", `${m.short_term?.period || "M5"}`, m.short_term);
    drawProb("ai-prob-med", `${m.medium_term?.period || "H1"}`, m.medium_term);

    const drawPlan = (elId, lbl, pl) => {
      const el = $(elId);
      if (!el || !pl) return;
      const aCls = pl.action === "LONG" ? "emerald" : pl.action === "SHORT" ? "coral" : "amber";
      el.innerHTML = `
        <div class="ai-kv">
          <strong>${lbl} (${pl.period})</strong>
          <span class="mono ${aCls}"><strong>${pl.action} · ${pl.confidence}</strong></span>
        </div>
        <div class="ai-kv">
          <span>${lang === "zh" ? "入场区" : "Entry"}</span>
          <span class="mono cyan" title="${pl.entry_zone}">${pl.entry_zone}</span>
        </div>
        <div class="ai-plan-lv">
          <div class="ai-lv-cell" title="SL -${fmtUSD(pl.risk_usd)}"><span>SL -${fmtUSDc(pl.risk_usd)}</span><strong class="coral">${fmtPrice(pl.sl_price, dig)}</strong></div>
          <div class="ai-lv-cell"><span>TP1 +${pl.be_trigger_r}R</span><strong class="cyan">${fmtPrice(pl.tp1_price, dig)}</strong></div>
          <div class="ai-lv-cell" title="TP2 +${fmtUSD(pl.reward_usd)}"><span>TP2 +${fmtUSDc(pl.reward_usd)}</span><strong class="emerald">${fmtPrice(pl.tp2_price, dig)}</strong></div>
        </div>
        <div class="ai-kv">
          <span class="mono">1/4 Kelly <strong class="cyan">${pl.lot_size}</strong> · 1:<strong class="emerald">${pl.rr_ratio}</strong></span>
          <button class="mini-btn cyan-btn" onclick="window.__sniperExecute('${m.symbol}', '${pl.side}')">${lang === "zh" ? "风控执行" : "Exec"}</button>
        </div>`;
    };
    drawPlan("ai-plan-short", lang === "zh" ? "短线计划" : "Short Plan", m.plans.short_term);
    drawPlan("ai-plan-med", lang === "zh" ? "波段计划" : "Swing Plan", m.plans.medium_term);

    const pats = m.patterns || [];
    if ($("ai-patterns-list")) {
      $("ai-patterns-list").innerHTML = pats.length
        ? pats
            .map(
              (p) => `
            <div class="ai-pat-row" title="${lang === "zh" ? p.detail_zh : p.detail_en}">
              <span><strong class="mono cyan">[${p.tf}]</strong> ${lang === "zh" ? p.name_zh : p.name_en}</span>
              <span class="${p.bias === "BULL" ? "emerald" : p.bias === "BEAR" ? "coral" : "amber"}">${p.bias} ${fmtPrice(p.level, dig)}</span>
            </div>`
            )
            .join("")
        : `<div class="dim" style="font-size:10px;padding:6px;">${lang === "zh" ? "暂无显著反转形态，按趋势结构运行" : "No extreme reversal pattern"}</div>`;
      fitWholeRows($("ai-patterns-list"), 150);
    }

    const sInd = m.short_term?.indicators || [];
    const mInd = m.medium_term?.indicators || [];
    if ($("ai-indicators-list")) {
      const sPer = m.short_term?.period || "M5";
      const mPer = m.medium_term?.period || "H1";
      const head = `<div class="ai-ind-row ai-ind-head"><span>${lang === "zh" ? "指标" : "IND"}</span><span>${sPer}</span><span>${mPer}</span></div>`;
      $("ai-indicators-list").innerHTML = head + sInd
        .map((si, idx) => {
          const mi = mInd[idx] || { signal: "NEUTRAL", value: "--" };
          const c1 = si.signal === "BULL" ? "emerald" : si.signal === "BEAR" ? "coral" : "dim";
          const c2 = mi.signal === "BULL" ? "emerald" : mi.signal === "BEAR" ? "coral" : "dim";
          return `<div class="ai-ind-row"><span class="dim" title="${si.name}">${si.name.split(" ")[0]}</span><span class="${c1}" title="${sPer} ${si.signal} ${si.value ?? ""}">${si.signal}</span><span class="${c2}" title="${mPer} ${mi.signal} ${mi.value ?? ""}">${mi.signal}</span></div>`;
        })
        .join("");
    }

    const pBadge = $("ai-port-badge");
    if (pBadge) {
      pBadge.textContent = `${pa.status || "FLAT"} · ${pa.count || 0}`;
      pBadge.className = `ai-pill mono ${pa.status || ""}`;
    }
    const pSum = $("ai-port-summary");
    if (pSum) {
      pSum.textContent = lang === "zh" ? pa.summary_zh : pa.summary_en;
      pSum.className = `ai-port-summary ${pa.status || ""}`;
    }
    const pList = $("ai-pos-list");
    const posArr = pa.positions || [];
    if (pList) {
      if (!posArr.length) {
        pList.innerHTML = `<div class="empty-pos">${T("empty_pos")}</div>`;
      } else {
        pList.innerHTML = posArr
          .map((p) => {
            const rs = lang === "zh" ? p.reasons_zh : p.reasons_en;
            return `
            <div class="ai-pos-card ${p.risk_grade}">
              <div class="ai-kv">
                <span class="mono"><strong class="${p.side === "buy" ? "emerald" : "coral"}">${p.side.toUpperCase()} ${p.symbol} ${p.volume}</strong> <span class="dim">#${p.ticket}</span></span>
                <span class="ai-pill ${p.risk_grade}">${lang === "zh" ? p.action_zh : p.action_en}</span>
              </div>
              <div class="ai-kv mono">
                <span>${p.entry_price} → ${p.current_price} (<strong class="${p.unrealized_pnl_usd >= 0 ? "emerald" : "coral"}">${fmtUSD(p.unrealized_pnl_usd, true)}</strong>)</span>
                <span>${lang === "zh" ? "健康" : "HP"} <strong>${p.health_score}/100</strong> · 1-ATR <strong class="${p.one_atr_pct >= 2.5 ? "coral" : "emerald"}">${fmtUSD(p.one_atr_usd)} (${p.one_atr_pct}%)</strong></span>
              </div>
              <div class="ai-plan-lv">
                <div class="ai-lv-cell"><span>${lang === "zh" ? "建议 SL" : "Sug SL"}</span><strong class="coral">${p.suggested_sl}</strong></div>
                <div class="ai-lv-cell"><span>${lang === "zh" ? "建议 TP1" : "Sug TP1"}</span><strong class="cyan">${p.suggested_tp1}</strong></div>
                <div class="ai-lv-cell"><span>${lang === "zh" ? "建议 TP2" : "Sug TP2"}</span><strong class="emerald">${p.suggested_tp2}</strong></div>
              </div>
              <ul class="ai-pos-reasons">${rs.map((x) => `<li>• ${x}</li>`).join("")}</ul>
              <div class="ai-pos-actions">
                <button class="mini-btn cyan-btn" onclick="window.__applyPosSltp(${p.ticket}, ${p.suggested_sl}, ${p.suggested_tp2})">${lang === "zh" ? "一键应用建议 SL/TP" : "Apply SL/TP"}</button>
                <button class="mini-btn coral-btn" onclick="window.__closeMt5('${p.ticket}')">${T("btn_close")}</button>
              </div>
            </div>`;
          })
          .join("");
      }
    }
  }

  window.__applyPosSltp = async (ticket, sl, tp) => {
    const r = await fetch(`/api/ai/positions/${encodeURIComponent(ticket)}/apply-sltp`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sl, tp }),
    });
    const d = await r.json();
    if (r.ok && d.ok) {
      showToast(`MT5 #${ticket} SL=${sl} / TP=${tp} updated`, "info");
      await loadAiAnalysis(focusSymbol, true);
    } else {
      showToast(d.detail || d.error || "Modify SL/TP rejected (check MT5 Algo Trading)", "err");
    }
  };

  // ===== PANEL 1: WALLET (100% REAL MT5 ACCOUNT) =====
  function renderWallet(wallet) {
    if (!wallet) return;
    $("wallet-mode-tag").textContent = `MT5 · ${wallet.mode}`;
    const eqVal = Number(wallet.mt5_equity || 0);
    const eqEl = $("wallet-mt5-eq");
    eqEl.textContent = fmtUSD(eqVal);
    flashTick(eqEl, eqVal, "wallet_eq");

    const pnlEl = $("wallet-mt5-pnl");
    const fpnl = Number(wallet.mt5_floating_pnl || 0);
    pnlEl.textContent = fmtUSD(fpnl, true);
    pnlEl.className = `hero-pnl mono ${fpnl >= 0 ? "emerald" : "coral"}`;
    flashTick(pnlEl, fpnl, "wallet_pnl");

    $("wallet-mt5-bal").textContent = fmtUSD(wallet.mt5_balance);
    $("wallet-mt5-free").textContent = fmtUSD(wallet.mt5_margin_free);
    $("wallet-hist-pnl").textContent = fmtUSD(wallet.mt5_history_pnl, true);
    $("wallet-winrate").textContent = T("win_lbl")(Number(wallet.win_rate_pct || 0).toFixed(1));

    const sp = setupHiDPI($("canvas-wallet-spark"));
    if (sp) {
      const { ctx, w, h } = sp;
      ctx.clearRect(0, 0, w, h);
      const pts = (wallet.equity_sparkline || []).map((x) => Number(x.mt5_equity || 0)).filter((v) => v > 0);
      if (pts.length >= 2) {
        const min = Math.min(...pts);
        const max = Math.max(...pts);
        const span = Math.max(max - min, 0.5);
        ctx.beginPath();
        pts.forEach((v, i) => {
          const x = (i / (pts.length - 1)) * w;
          const y = h - 4 - ((v - min) / span) * (h - 8);
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        });
        ctx.strokeStyle = PAL.accent;
        ctx.lineWidth = 1.6;
        ctx.stroke();

        ctx.lineTo(w, h);
        ctx.lineTo(0, h);
        ctx.closePath();
        const grad = ctx.createLinearGradient(0, 0, 0, h);
        grad.addColorStop(0, "rgba(45, 212, 191, 0.18)");
        grad.addColorStop(1, "rgba(45, 212, 191, 0.0)");
        ctx.fillStyle = grad;
        ctx.fill();
      }
    }

    const box = $("outcome-matrix");
    const outcomes = wallet.outcomes_matrix || [];
    let html = "";
    for (let i = 0; i < 36; i++) {
      const item = outcomes[i];
      if (!item) {
        html += `<div class="om-cell">·</div>`;
      } else {
        const cls = item.win ? "win" : "loss";
        const lbl = item.win ? "+" : "-";
        const title = `${item.symbol} ${item.side.toUpperCase()} ${fmtUSD(item.pnl_usd, true)} (${item.mode})`;
        html += `<div class="om-cell ${cls}" title="${title}">${lbl}</div>`;
      }
    }
    box.innerHTML = html;
  }

  // ===== PANEL 2: ENTANGLEMENT MAP =====
  function renderEntanglement(ent) {
    if (!ent) return;
    $("ent-avg-corr").textContent = T("avg_corr_lbl")(Number(ent.avg_corr || 0).toFixed(2));

    const hr = setupHiDPI($("canvas-ent-hist"));
    if (hr) {
      const { ctx, w, h } = hr;
      ctx.clearRect(0, 0, w, h);
      const vals = ent.histogram || [];
      if (vals.length) {
        const bw = Math.max(3, (w - 4) / vals.length - 2);
        vals.forEach((v, i) => {
          const mag = Math.min(1, Math.abs(v));
          const bh = Math.max(3, mag * (h - 4));
          ctx.fillStyle = v >= 0 ? "rgba(45, 212, 191, 0.78)" : "rgba(244, 63, 94, 0.78)";
          ctx.fillRect(2 + i * (bw + 2), h - bh, bw, bh);
        });
      }
    }

    const rr = setupHiDPI($("canvas-entanglement"));
    if (rr) {
      const { ctx, w, h } = rr;
      ctx.clearRect(0, 0, w, h);
      const cx = w / 2;
      const cy = h / 2;
      const radius = Math.max(30, Math.min(w / 2 - 40, h / 2 - 20));

      [0.35, 0.68, 1.0].forEach((f) => {
        ctx.beginPath();
        ctx.arc(cx, cy, radius * f, 0, Math.PI * 2);
        ctx.strokeStyle = "rgba(255, 255, 255, 0.08)";
        ctx.lineWidth = 1;
        ctx.stroke();
      });

      const nodes = ent.nodes || [];
      const posMap = {};
      nodes.forEach((n) => {
        posMap[n.id] = { x: cx + Math.cos(n.angle) * radius, y: cy + Math.sin(n.angle) * radius };
      });

      (ent.edges || []).forEach((e) => {
        const a = posMap[e.source];
        const b = posMap[e.target];
        if (!a || !b) return;
        const strength = Math.abs(e.corr);
        ctx.beginPath();
        ctx.moveTo(a.x, a.y);
        ctx.quadraticCurveTo(cx, cy, b.x, b.y);
        ctx.strokeStyle = e.positive
          ? `rgba(45, 212, 191, ${0.16 + strength * 0.6})`
          : `rgba(244, 63, 94, ${0.18 + strength * 0.6})`;
        ctx.lineWidth = 0.75 + strength * 1.3;
        ctx.stroke();
      });

      nodes.forEach((n) => {
        const p = posMap[n.id];
        ctx.beginPath();
        ctx.arc(p.x, p.y, 4, 0, Math.PI * 2);
        ctx.fillStyle = n.last_ret_pct >= 0 ? PAL.emerald : PAL.coral;
        ctx.fill();
        ctx.font = "600 8.5px 'JetBrains Mono', monospace";
        ctx.fillStyle = PAL.text;
        const ca = Math.cos(n.angle);
        const sa = Math.sin(n.angle);
        const lx = cx + ca * (radius + 8);
        const ly = cy + sa * (radius + 10);
        ctx.textAlign = ca > 0.3 ? "left" : ca < -0.3 ? "right" : "center";
        ctx.textBaseline = "middle";
        ctx.fillText(n.id, lx, ly);
      });
    }

    const pr = setupHiDPI($("canvas-ent-pulse"));
    if (pr) {
      const { ctx, w, h } = pr;
      ctx.clearRect(0, 0, w, h);
      const count = 42;
      for (let i = 0; i < count; i++) {
        const v = Math.abs(Math.sin(i * 0.65 + torusAngle * 2.2));
        const bh = 3 + v * (h - 4);
        ctx.fillStyle = i % 5 === 0 ? "rgba(244, 63, 94, 0.72)" : "rgba(45, 212, 191, 0.45)";
        ctx.fillRect((i / count) * w, (h - bh) / 2, 2, bh);
      }
    }
  }

  // ===== PANEL 5: MICROFISH 6-AGENT 3D TORUS =====
  function renderMicrofish(mf) {
    if (!mf) return;
    const dir = mf.consensus_direction || "UP";
    const sym = mf.symbol || focusSymbol || "MT5";
    $("microfish-consensus").textContent = `${sym} · ${dir} (${Number(mf.consensus_score || 50).toFixed(0)})`;
    $("torus-tag").textContent = `${sym} · ${dir}`;

    const agents = mf.agents || {};
    const names = ["TAPE", "FLOW", "BOOK", "MM", "ARB", "MACRO"];
    const trackLabels = T("track_names");
    const colors = {
      TAPE: PAL.accent,
      FLOW: PAL.emerald,
      BOOK: PAL.purple,
      MM: PAL.amber,
      ARB: PAL.sky,
      MACRO: PAL.coral,
    };
    $("agent-tracks").innerHTML = names
      .map((name) => {
        const v = Number(agents[name] ?? 50);
        return `
          <div class="track-row">
            <div class="track-top">
              <span style="color:${colors[name]}">${trackLabels[name] || name}</span>
              <span>${v.toFixed(0)}</span>
            </div>
            <div class="track-bar-bg">
              <div class="track-bar-fill" style="width:${Math.min(100, Math.max(4, v))}%;background:${colors[name]}"></div>
            </div>
          </div>`;
      })
      .join("");

    const wr = setupHiDPI($("canvas-mf-wave"));
    if (wr) {
      const { ctx, w, h } = wr;
      ctx.clearRect(0, 0, w, h);
      const wave = mf.wave_series || [];
      ctx.strokeStyle = "rgba(255,255,255,0.08)";
      ctx.beginPath();
      ctx.moveTo(0, h / 2);
      ctx.lineTo(w, h / 2);
      ctx.stroke();

      const pts = wave.length >= 2 ? wave : [0, 0.5, -0.3, 1.1, 0.8, 1.4];
      const maxAbs = Math.max(3, ...pts.map((x) => Math.abs(x)));
      [
        { color: PAL.accent, mult: 1.0 },
        { color: PAL.purple, mult: -0.65 },
      ].forEach((line) => {
        ctx.beginPath();
        pts.forEach((v, i) => {
          const x = (i / (pts.length - 1)) * w;
          const y = h / 2 - ((v * line.mult) / maxAbs) * (h * 0.4);
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        });
        ctx.strokeStyle = line.color;
        ctx.lineWidth = 1.5;
        ctx.stroke();
      });
    }

    const dr = setupHiDPI($("canvas-mf-density"));
    if (dr) {
      const { ctx, w, h } = dr;
      ctx.clearRect(0, 0, w, h);
      const dens = mf.density_histogram || [];
      if (dens.length) {
        const bw = (w - 4) / dens.length;
        dens.forEach((v, i) => {
          const bh = Math.max(2, v * (h - 6));
          const ratio = i / dens.length;
          const color = ratio < 0.35 ? PAL.accent : ratio < 0.7 ? PAL.purple : PAL.coral;
          ctx.fillStyle = color;
          ctx.fillRect(2 + i * bw, h - bh, Math.max(2, bw - 2), bh);
        });
      }
    }
  }

  function animateTorus() {
    torusAngle += 0.011;
    const tr = setupHiDPI($("canvas-torus"));
    if (tr) {
      const { ctx, w, h } = tr;
      ctx.clearRect(0, 0, w, h);
      const cx = w * 0.5;
      const cy = h * 0.48;
      const R = Math.min(w, h) * 0.27;
      const r = Math.min(w, h) * 0.132;

      const mf = latestState?.microfish || {};
      const score = Number(mf.consensus_score || 55);
      const isUp = (mf.consensus_direction || "UP") === "UP";

      // Subtle architectural orbital rings
      ctx.save();
      ctx.beginPath();
      ctx.ellipse(cx, cy, R * 1.44, R * 0.48, torusAngle * 0.3, 0, Math.PI * 2);
      ctx.strokeStyle = "rgba(45, 212, 191, 0.14)";
      ctx.lineWidth = 1;
      ctx.stroke();
      ctx.beginPath();
      ctx.ellipse(cx, cy, R * 1.28, R * 0.42, -torusAngle * 0.24, 0, Math.PI * 2);
      ctx.strokeStyle = "rgba(139, 92, 246, 0.15)";
      ctx.lineWidth = 1;
      ctx.stroke();
      ctx.restore();

      const uSteps = 44;
      const vSteps = 18;
      const cosA = Math.cos(torusAngle);
      const sinA = Math.sin(torusAngle);
      const cosB = Math.cos(0.62);
      const sinB = Math.sin(0.62);

      const projected = [];
      for (let i = 0; i < uSteps; i++) {
        const u = (i / uSteps) * Math.PI * 2;
        for (let j = 0; j < vSteps; j++) {
          const v = (j / vSteps) * Math.PI * 2;
          const x0 = (R + r * Math.cos(v)) * Math.cos(u);
          const y0 = (R + r * Math.cos(v)) * Math.sin(u);
          const z0 = r * Math.sin(v);

          const x1 = x0 * cosA + z0 * sinA;
          const z1 = -x0 * sinA + z0 * cosA;
          const y2 = y0 * cosB - z1 * sinB;
          const z2 = y0 * sinB + z1 * cosB;

          const depth = (z2 + R + r) / (2 * (R + r));
          projected.push({ x: cx + x1, y: cy + y2, z: z2, depth, i, j });
        }
      }

      projected.sort((a, b) => a.z - b.z);
      for (const p of projected) {
        const alpha = 0.12 + p.depth * 0.72;
        const size = 0.8 + p.depth * 1.55;
        if ((p.i + p.j) % 19 === 0 && p.depth > 0.62) {
          ctx.fillStyle = isUp ? `rgba(45, 212, 191, ${alpha})` : `rgba(244, 63, 94, ${alpha})`;
          ctx.beginPath();
          ctx.arc(p.x, p.y, size + 1.3, 0, Math.PI * 2);
          ctx.fill();
        } else if ((p.i * 3 + p.j) % 29 === 0 && p.depth > 0.55) {
          ctx.fillStyle = `rgba(139, 92, 246, ${alpha})`;
          ctx.beginPath();
          ctx.arc(p.x, p.y, size + 0.9, 0, Math.PI * 2);
          ctx.fill();
        } else {
          ctx.fillStyle = `rgba(186, 206, 232, ${alpha * 0.68})`;
          ctx.fillRect(p.x, p.y, size, size);
        }
      }

      ctx.font = "600 10px 'JetBrains Mono', monospace";
      ctx.fillStyle = PAL.text2;
      ctx.textAlign = "center";
      ctx.fillText(`${focusSymbol || "MT5"} · SCORE ${score.toFixed(0)}`, cx, h - 10);
    }

    requestAnimationFrame(animateTorus);
  }

  // ===== PANEL 6: WATCH RIVER 500MS DEPTH =====
  function renderWatchRiver(river) {
    if (!river || !river.length) return;
    const latest = river[river.length - 1];
    $("river-meta").textContent = `${latest.symbol || focusSymbol} · ${Number(latest.spread_bps || 0).toFixed(2)} BPS · IMB ${Number(latest.depth_imbalance || 0).toFixed(2)}`;

    const r1 = setupHiDPI($("canvas-river-delta"));
    if (r1) {
      const { ctx, w, h } = r1;
      ctx.clearRect(0, 0, w, h);
      const sub = river.slice(-18);
      const bw = Math.max(3, w / sub.length - 2);
      sub.forEach((b, i) => {
        const d = Number(b.delta || 0);
        const bh = Math.max(4, Math.min(1, Math.abs(d) + 0.25) * (h - 6));
        ctx.fillStyle = d >= 0 ? (d > 0.25 ? PAL.accent : "#38bdf8") : d < -0.25 ? PAL.coral : PAL.amber;
        ctx.fillRect(i * (bw + 2), h - bh, bw, bh);
      });
    }

    const r2 = setupHiDPI($("canvas-river-scatter"));
    if (r2) {
      const { ctx, w, h } = r2;
      ctx.clearRect(0, 0, w, h);
      river.forEach((b, i) => {
        const x = (i / Math.max(river.length - 1, 1)) * (w - 8) + 4;
        const y = h / 2 - Math.max(-1, Math.min(1, Number(b.depth_imbalance || 0) * 1.4)) * (h * 0.36);
        ctx.beginPath();
        ctx.arc(x, y, 2.2, 0, Math.PI * 2);
        ctx.fillStyle = b.delta >= 0 ? "rgba(45, 212, 191, 0.85)" : "rgba(16, 216, 139, 0.7)";
        ctx.fill();
      });
    }

    const r3 = setupHiDPI($("canvas-river-depth"));
    if (r3) {
      const { ctx, w, h } = r3;
      ctx.clearRect(0, 0, w, h);
      const sub = river.slice(-24);
      const maxT = Math.max(10, ...sub.map((b) => (b.upticks || 0) + (b.downticks || 0)));
      const bw = Math.max(2, w / sub.length - 1.5);
      sub.forEach((b, i) => {
        const tot = (b.upticks || 0) + (b.downticks || 0);
        const bh = Math.max(3, (tot / maxT) * (h - 6));
        ctx.fillStyle = "rgba(139, 92, 246, 0.72)";
        ctx.fillRect(i * (bw + 1.5), h - bh, bw, bh);
      });
    }

    const rs = setupHiDPI($("canvas-river-stacked"));
    if (rs) {
      const { ctx, w, h } = rs;
      ctx.clearRect(0, 0, w, h);
      const sub = river.slice(-30);
      const layerColors = ["#1e3a5f", "#4c1d95", "#0f766e", "#b45309", "#2dd4bf"];
      const bw = Math.max(6, (w - 8) / sub.length - 3);
      sub.forEach((b, i) => {
        const layers = b.layers || [16, 14, 12, 12, 8];
        const sum = layers.reduce((acc, v) => acc + v, 0) || 1;
        let yCursor = h - 2;
        const x = 4 + i * (bw + 3);
        layers.forEach((val, li) => {
          const segH = Math.max(2, (val / Math.max(sum, 110)) * (h - 8));
          yCursor -= segH;
          ctx.fillStyle = layerColors[li % layerColors.length];
          ctx.fillRect(x, yCursor, bw, segH - 1);
        });
      });
    }
  }

  // ===== PANEL 11: EDGE OSCILLATOR =====
  function renderEdgeOscillator(eo) {
    if (!eo) return;
    const cur = eo.current || {};
    const edge = Number(cur.edge_cents || 0);
    const dir = cur.direction || "UP";
    $("edge-sharp-tag").textContent = `${cur.symbol || focusSymbol} · ${cur.sharp_tag || dir}`;
    const mainEl = $("edge-val-main");
    mainEl.textContent = `${edge >= 0 ? "+" : ""}${edge.toFixed(2)}¢ ${dir}`;
    mainEl.className = `edge-big ${edge >= 0 ? "cyan" : "coral"}`;
    $("edge-val-opp").textContent = `${Number(cur.opp_edge_cents || 0).toFixed(2)}¢`;
    $("edge-val-prob").textContent = Number(cur.model_prob || 0.5).toFixed(3);
    $("edge-val-vel").textContent = Number(cur.velocity || 500).toFixed(1);

    const er = setupHiDPI($("canvas-edge"));
    if (!er) return;
    const { ctx, w, h } = er;
    ctx.clearRect(0, 0, w, h);
    const hist = eo.history || [];
    if (hist.length < 2) return;

    ctx.strokeStyle = "rgba(255,255,255,0.09)";
    ctx.setLineDash([3, 3]);
    ctx.beginPath();
    ctx.moveTo(0, h / 2);
    ctx.lineTo(w, h / 2);
    ctx.stroke();
    ctx.setLineDash([]);

    const mapY = (p) => h - 8 - ((Math.max(0.32, Math.min(0.68, p)) - 0.32) / 0.36) * (h - 16);

    ctx.beginPath();
    hist.forEach((pt, i) => {
      const x = (i / (hist.length - 1)) * w;
      const y = mapY(pt.model);
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.lineTo(w, h - 4);
    ctx.lineTo(0, h - 4);
    ctx.closePath();
    const grad = ctx.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, "rgba(45, 212, 191, 0.28)");
    grad.addColorStop(1, "rgba(45, 212, 191, 0.01)");
    ctx.fillStyle = grad;
    ctx.fill();

    [
      { key: "model", color: PAL.accent, lw: 1.8 },
      { key: "book", color: PAL.amber, lw: 1.2 },
      { key: "sharp", color: PAL.purple, lw: 1.25 },
    ].forEach((s) => {
      ctx.beginPath();
      hist.forEach((pt, i) => {
        const x = (i / (hist.length - 1)) * w;
        const y = mapY(pt[s.key]);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      });
      ctx.strokeStyle = s.color;
      ctx.lineWidth = s.lw;
      ctx.stroke();
    });
  }

  // ===== PANEL 12: MONTE CARLO 100-PATH EXIT SIMULATOR =====
  function renderMonteCarlo(mc) {
    if (!mc) return;
    $("mc-ptp").textContent = Number(mc.prob_tp || 0.5).toFixed(2);
    $("mc-psl").textContent = Number(mc.prob_sl || 0.5).toFixed(2);
    $("mc-sharpe").textContent = Number(mc.mc_sharpe || 0).toFixed(2);
    const ev = Number(mc.ev_pct || 0);
    const evEl = $("mc-ev");
    evEl.textContent = `${ev >= 0 ? "+" : ""}${ev.toFixed(1)}%`;
    evEl.className = `mc-val ${ev >= 0 ? "emerald" : "coral"}`;
    $("mc-hold").textContent = mc.hold_time_str || "2:30";
    $("mc-var").textContent = `${Number(mc.tail_var_pct || 0).toFixed(1)}%`;

    const mr = setupHiDPI($("canvas-mc"));
    if (!mr) return;
    const { ctx, w, h } = mr;
    ctx.clearRect(0, 0, w, h);

    const allPaths = [...(mc.paths_up || []), ...(mc.paths_dn || [])];
    if (!allPaths.length) return;
    let minV = Number(mc.sl_line || -0.5);
    let maxV = Number(mc.tp_line || 0.5);
    allPaths.forEach((p) =>
      p.forEach((v) => {
        if (v < minV) minV = v;
        if (v > maxV) maxV = v;
      })
    );
    const span = Math.max(maxV - minV, 0.2);
    const mapY = (v) => h - 6 - ((v - minV) / span) * (h - 12);

    ctx.strokeStyle = "rgba(255,255,255,0.12)";
    ctx.beginPath();
    ctx.moveTo(0, mapY(0));
    ctx.lineTo(w, mapY(0));
    ctx.stroke();

    (mc.paths_dn || []).forEach((path) => {
      ctx.beginPath();
      path.forEach((v, i) => {
        const x = (i / (path.length - 1)) * w;
        const y = mapY(v);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      });
      ctx.strokeStyle = "rgba(244, 63, 94, 0.34)";
      ctx.lineWidth = 1;
      ctx.stroke();
    });

    (mc.paths_up || []).forEach((path) => {
      ctx.beginPath();
      path.forEach((v, i) => {
        const x = (i / (path.length - 1)) * w;
        const y = mapY(v);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      });
      ctx.strokeStyle = "rgba(45, 212, 191, 0.42)";
      ctx.lineWidth = 1;
      ctx.stroke();
    });
  }

  // ===== PANEL 10: SCORE LADDER =====
  function renderScoreLadder(rows) {
    if (!rows || !rows.length) return;
    const actMap = T("action_map");
    const container = $("score-ladder");
    const tunedSet = new Set(latestState?.header?.tuned_symbols || ["XAUUSDz", "USTECz", "BTCUSDz"]);

    container.innerHTML = rows
      .map((r, idx) => {
        const sc = Number(r.score || 0);
        const badgeCls = sc >= 60 ? "high" : sc >= 50 ? "mid" : "low";
        const gaugeColor = sc >= 60 ? PAL.accent : sc >= 50 ? PAL.amber : PAL.coral;
        const edge = Number(r.edge_cents || 0);
        const edgeCls = edge >= 2.5 ? "cyan" : edge >= 0 ? "emerald" : "coral";
        const selCls = r.symbol === focusSymbol ? "selected" : "";
        const tStar = tunedSet.has(r.symbol) ? `<span class="tuned-star" title="Walk-Forward Tuned">★</span>` : "";
        return `
          <div class="ladder-row ${selCls}" data-sym="${r.symbol}">
            <div class="score-badge ${badgeCls}">${sc.toFixed(0)}</div>
            <div class="ladder-label" title="${r.symbol}">${r.contract_label}${tStar}</div>
            <div class="action-tag ${r.action}">${actMap[r.action] || r.action}</div>
            <div class="gauge-wrap">
              <div class="gauge-fill" style="width:${Math.min(100, Math.max(4, sc))}%;background:${gaugeColor}"></div>
              <div class="gauge-thresh"></div>
            </div>
            <canvas class="ladder-spark" id="lspark-${idx}" width="76" height="18"></canvas>
            <div class="ladder-edge ${edgeCls}">${edge >= 0 ? "+" : ""}${edge.toFixed(1)}¢</div>
          </div>`;
      })
      .join("");

    container.querySelectorAll(".ladder-row").forEach((el, idx) => {
      el.addEventListener("click", () => switchFocusSymbol(el.getAttribute("data-sym")));
      const r = rows[idx];
      const canvas = $(`lspark-${idx}`);
      if (canvas && r.sparkline && r.sparkline.length >= 2) {
        const ctx = canvas.getContext("2d");
        ctx.clearRect(0, 0, 76, 18);
        const vals = r.sparkline;
        const min = Math.min(...vals, 30);
        const max = Math.max(...vals, 70);
        const span = Math.max(max - min, 1);
        ctx.beginPath();
        vals.forEach((v, i) => {
          const x = (i / (vals.length - 1)) * 74 + 1;
          const y = 16 - ((v - min) / span) * 14;
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        });
        ctx.strokeStyle = r.score >= 60 ? PAL.accent : PAL.amber;
        ctx.lineWidth = 1.3;
        ctx.stroke();
      }
    });
  }

  // ===== PANEL 13: SCORE MIX =====
  function renderScoreMix(sm) {
    if (!sm) return;
    const stream = sm.stream || [];
    $("scoremix-count").textContent = `${stream.length} OBS · DUCKDB`;

    const br = setupHiDPI($("canvas-score-bands"));
    if (br) {
      const { ctx, w, h } = br;
      ctx.clearRect(0, 0, w, h);
      const bands = sm.bands || [];
      const maxB = Math.max(1, ...bands);
      const palette = [
        "#334155", "#3b82f6", "#0ea5e9", "#2dd4bf", "#10d88b", "#34d399",
        "#f59e0b", "#fbbf24", "#f97316", "#fb7185", "#f43f5e", "#e11d48",
      ];
      const bw = (w - 8) / Math.max(bands.length, 1);
      bands.forEach((cnt, i) => {
        const bh = Math.max(2, (cnt / maxB) * (h - 8));
        ctx.fillStyle = palette[i % palette.length];
        ctx.fillRect(4 + i * bw, h - bh - 2, Math.max(3, bw - 3), bh);
      });
    }

    const sr = setupHiDPI($("canvas-score-stream"));
    if (sr) {
      const { ctx, w, h } = sr;
      ctx.clearRect(0, 0, w, h);
      const y60 = h - 4 - (60 / 100) * (h - 8);
      ctx.strokeStyle = "rgba(45, 212, 191, 0.28)";
      ctx.setLineDash([2, 3]);
      ctx.beginPath();
      ctx.moveTo(0, y60);
      ctx.lineTo(w, y60);
      ctx.stroke();
      ctx.setLineDash([]);

      stream.forEach((pt, i) => {
        const x = (i / Math.max(stream.length - 1, 1)) * (w - 8) + 4;
        const y = h - 4 - (Math.max(0, Math.min(100, pt.score)) / 100) * (h - 8);
        ctx.beginPath();
        ctx.arc(x, y, pt.score >= 60 ? 2.7 : 1.9, 0, Math.PI * 2);
        ctx.fillStyle = pt.score >= 60 ? PAL.accent : pt.score >= 50 ? PAL.amber : PAL.coral;
        ctx.fill();
      });
    }
  }

  // ===== PANEL 9: TRADE TAPE (100% REAL MT5 POSITIONS WITH #TICKET) =====
  function renderTradeTape(tape) {
    if (!tape) return;
    const openMt5 = tape.open_mt5_positions || [];
    const totalOpen = openMt5.length;
    $("tape-pos-count").textContent = T("open_pos_cnt")(totalOpen);

    const tr = setupHiDPI($("canvas-trade-tape"));
    if (tr) {
      const { ctx, w, h } = tr;
      ctx.clearRect(0, 0, w, h);
      const pts = (tape.stream || []).filter((p) => Number(p.price) > 0);
      if (pts.length >= 2) {
        const prices = pts.map((p) => p.price);
        const min = Math.min(...prices);
        const max = Math.max(...prices);
        const span = Math.max(max - min, 0.0001);
        ctx.beginPath();
        pts.forEach((p, i) => {
          const x = (i / (pts.length - 1)) * (w - 12) + 6;
          const y = h - 8 - ((p.price - min) / span) * (h - 16);
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        });
        ctx.strokeStyle = "rgba(45, 212, 191, 0.65)";
        ctx.lineWidth = 1.4;
        ctx.stroke();

        pts.forEach((p, i) => {
          if (i % 2 !== 0 && !p.has_fill) return;
          const x = (i / (pts.length - 1)) * (w - 12) + 6;
          const y = h - 8 - ((p.price - min) / span) * (h - 16);
          const rad = p.has_fill ? 6.2 : Math.min(4.8, Math.max(2.1, Number(p.size || 2) * 0.4));
          ctx.beginPath();
          ctx.arc(x, y, rad, 0, Math.PI * 2);
          ctx.fillStyle = p.side === "buy" ? "rgba(16, 216, 139, 0.45)" : "rgba(244, 63, 94, 0.45)";
          ctx.fill();
          ctx.strokeStyle = p.side === "buy" ? PAL.emerald : PAL.coral;
          ctx.lineWidth = 1;
          ctx.stroke();
        });
      }
    }

    const box = $("open-positions-box");
    if (!totalOpen) {
      box.innerHTML = `<div class="empty-pos">${T("empty_pos")}</div>`;
    } else {
      const closeLbl = T("btn_close");
      box.innerHTML = openMt5
        .map((p) => {
          const pnl = Number(p.unrealized_pnl_usd || 0);
          const beTag = p.be_locked ? " ⚡BE" : "";
          return `
            <div class="pos-item">
              <span class="pos-item-main" title="#${p.ticket} ${p.side.toUpperCase()} ${p.symbol} ${p.volume}">
                <strong class="${p.side === "buy" ? "emerald" : "coral"}">${p.side.toUpperCase()} ${p.symbol} ${p.volume}${beTag}</strong>
                <span class="pos-ticket">#${p.ticket}</span>
              </span>
              <span class="pos-item-right">
                <span class="${pnl >= 0 ? "emerald" : "coral"}">${fmtUSD(pnl, true)}</span>
                <button class="mini-btn coral-btn" onclick="window.__closeMt5('${p.ticket}')">${closeLbl}</button>
              </span>
            </div>`;
        })
        .join("");
    }
  }

  // ===== PANEL 14: AGENT LOG =====
  function renderAgentLog(logs) {
    if (!logs) return;
    const tagMap = T("tag_map");
    $("agent-log-list").innerHTML = logs
      .map(
        (l) => `
      <div class="log-row">
        <span class="log-ts">${l.ts}</span>
        <span class="log-tag ${l.tag}">${tagMap[l.tag] || l.tag}</span>
        <span class="log-mkt" title="${l.market}">${l.market}</span>
        <span class="log-msg" title="${l.message}">${l.message}</span>
      </div>`
      )
      .join("");
  }

  // ===== HEADER & LIVE FEED =====
  function renderHeader(hdr, feed) {
    if (!hdr) return;
    if (!focusSymbol && hdr.focus_symbol) focusSymbol = hdr.focus_symbol;
    else if (hdr.focus_symbol && hdr.focus_symbol !== focusSymbol) focusSymbol = hdr.focus_symbol;

    $("hdr-focus-lbl").textContent = `${hdr.focus_symbol || "MT5"} (${hdr.focus_period || "M5"})`;
    const priceEl = $("hdr-focus-price");
    const priceNum = Number(hdr.focus_price || 0);
    priceEl.textContent = fmtPrice(priceNum, hdr.focus_digits);
    flashTick(priceEl, priceNum, `hdr_price_${hdr.focus_symbol || ""}`);

    $("hdr-scans").textContent = String(hdr.scan_count || 0);
    const edgeEl = $("hdr-edge");
    const e = Number(hdr.best_edge_cents || 0);
    edgeEl.textContent = `${e >= 0 ? "+" : ""}${e.toFixed(1)}¢`;
    edgeEl.className = `kpi-val mono ${e >= 2.5 ? "cyan" : e >= 0 ? "emerald" : "coral"}`;
    flashTick(edgeEl, e, "hdr_edge");

    $("hdr-prob").textContent = Number(hdr.model_prob || 0.5).toFixed(3);
    $("hdr-cycle").textContent = `#${hdr.cycle_num || 1} · ${hdr.cycle_countdown || "5:00"}`;
    $("hdr-utc").textContent = hdr.utc_time || "--:--:-- UTC";
    $("hdr-cycle").title = hdr.utc_time || "";

    $("btn-pairs").textContent = T("btn_pairs")(hdr.active_count || 0);
    periodOverride = hdr.period_override || "AUTO";
    document.querySelectorAll("#precision-pills .prec-pill").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-prec") === periodOverride);
    });

    const pill = $("mt5-status-pill");
    if (hdr.mt5_connected) {
      const algoStr = hdr.experts_trade_allowed ? T("algo_on") : T("algo_locked");
      const fullTxt = `MT5 ${hdr.mt5_server} · ${fmtUSD(hdr.mt5_equity)} · ${algoStr}`;
      pill.textContent = `MT5 · ${fmtUSD(hdr.mt5_equity)}`;
      pill.title = fullTxt;
      pill.className = "status-pill mono";
    } else {
      pill.textContent = T("mt5_disc");
      pill.title = T("mt5_disc");
      pill.className = "status-pill mono offline";
    }

    const modeBtn = $("btn-mode-toggle");
    const isLive = hdr.mode === "live";
    modeBtn.textContent = isLive ? T("btn_mode_live") : T("btn_mode_monitor");
    modeBtn.className = `ctrl-btn ${isLive ? "mode-live" : "mode-monitor"}`;

    const killBtn = $("btn-kill");
    killBtn.textContent = hdr.kill_switch ? T("btn_kill_active") : T("btn_kill");
    killBtn.className = `ctrl-btn btn-danger ${hdr.kill_switch ? "active" : ""}`;
    $("guard-status-tag").textContent = hdr.kill_switch ? T("guard_kill") : T("guard_on");

    renderSymbolTabs(hdr);

    if (feed && feed.length) {
      const text = feed
        .map(
          (f) =>
            `[${f.tag}] ${f.ts} · ${f.side} ${f.volume} @ ${Number(f.price).toFixed(2)} · ${fmtUSD(f.pnl_usd, true)} (${Number(f.pnl_pct).toFixed(2)}%)`
        )
        .join("   ◆   ");
      $("live-feed-marquee").textContent = `${text}   ◆   ${text}`;
    }
  }

  function applyState(state) {
    latestState = state;
    renderHeader(state.header, state.live_feed);
    liveTickCharts(state.header);
    krMaybeReload();
    if (state.kronos_live) krOnLiveUpdate(state.kronos_live, null);
    renderTradingBlocks(state.trading_blocks, state.ai_rationale);
    renderCompounding(state.compounding, state.session, state.news_shield);
    renderWallet(state.wallet);
    renderEntanglement(state.entanglement_map);
    renderMicrofish(state.microfish);
    renderWatchRiver(state.watch_river);
    renderEdgeOscillator(state.edge_oscillator);
    renderMonteCarlo(state.monte_carlo);
    renderScoreLadder(state.score_ladder);
    renderScoreMix(state.score_mix);
    renderTradeTape(state.trade_tape);
    renderAgentLog(state.agent_log);

    const now = Date.now();
    const refreshInterval = latestState?.header?.is_subminute ? 1800 : 6000;
    if (now - lastCandleFetch > refreshInterval && focusSymbol) {
      lastCandleFetch = now;
      refreshCandles(focusSymbol, periodOverride);
    }
    if (now - lastAiFetch > 18000 && focusSymbol) {
      lastAiFetch = now;
      loadAiAnalysis(focusSymbol, false);
    }
  }

  // ===== TRADING PAIR SELECTOR MODAL =====
  async function openPairsModal() {
    $("modal-pairs").classList.remove("hidden");
    const resp = await fetch("/api/symbols");
    symbolsCatalogCache = await resp.json();
    modalSelectedSet = new Set(symbolsCatalogCache.active_symbols || []);
    renderPairsModal();
  }

  function renderPairsModal() {
    if (!symbolsCatalogCache) return;
    const q = ($("pairs-search-input").value || "").trim().toUpperCase();
    const openCharts = symbolsCatalogCache.open_charts || [];
    const catalog = symbolsCatalogCache.catalog || [];
    const mwMap = {};
    (symbolsCatalogCache.market_watch || []).forEach((m) => { mwMap[m.symbol] = m; });

    $("pairs-open-hdr").textContent = T("pairs_open_hdr")(openCharts.length);
    $("pairs-catalog-hdr").textContent = T("pairs_cat_hdr")(catalog.length);
    $("pairs-selected-summary").textContent = T("pairs_sel_summary")(modalSelectedSet.size);

    const filtOpen = openCharts.filter(
      (c) => !q || c.symbol.toUpperCase().includes(q) || c.description.toUpperCase().includes(q)
    );
    $("pairs-open-grid").innerHTML = filtOpen
      .map((c) => {
        const checked = modalSelectedSet.has(c.symbol);
        const inds = (c.indicators || []).slice(0, 3).join(" · ");
        return `
          <div class="pair-item ${checked ? "checked" : ""}" data-pair="${c.symbol}">
            <div class="pair-top">
              <span>${checked ? "☑" : "☐"} ${c.symbol}</span>
              <span class="pair-tf-pill">${c.period}</span>
            </div>
            <div class="pair-sub" title="${c.description}">${c.description}</div>
            <div class="pair-quote">${fmtPrice(c.bid, c.digits)} / ${fmtPrice(c.ask, c.digits)}</div>
            <div class="pair-sub dim">${inds || "MT5 Chart"}</div>
          </div>`;
      })
      .join("");

    const openSet = new Set(openCharts.map((c) => c.symbol));
    const filtCat = catalog
      .filter((c) => !openSet.has(c.symbol))
      .filter((c) => !q || c.symbol.toUpperCase().includes(q) || c.description.toUpperCase().includes(q) || c.category.toUpperCase().includes(q))
      .slice(0, 60);

    $("pairs-catalog-grid").innerHTML = filtCat
      .map((c) => {
        const checked = modalSelectedSet.has(c.symbol);
        const mw = mwMap[c.symbol];
        return `
          <div class="pair-item ${checked ? "checked" : ""}" data-pair="${c.symbol}">
            <div class="pair-top">
              <span>${checked ? "☑" : "☐"} ${c.symbol}</span>
              <span class="dim" style="font-size:9px">${c.category}</span>
            </div>
            <div class="pair-sub" title="${c.description}">${c.description}</div>
            <div class="pair-quote">${mw ? `${fmtPrice(mw.bid, mw.digits)}` : "MT5 Catalog"}</div>
          </div>`;
      })
      .join("");

    document.querySelectorAll("#modal-pairs .pair-item").forEach((el) => {
      el.addEventListener("click", () => {
        const sym = el.getAttribute("data-pair");
        if (modalSelectedSet.has(sym)) modalSelectedSet.delete(sym);
        else modalSelectedSet.add(sym);
        renderPairsModal();
      });
    });
  }

  // ===== ALPHA LAB MODAL (6-FAMILY HIGH-WIN-RATE EXPLORATION) =====
  function renderTunedProfilesSection() {
    const wrap = $("alpha-tuned-section");
    if (!wrap) return;
    const profiles = latestState?.tuned_profiles || [];
    if (!profiles.length) {
      wrap.innerHTML = "";
      return;
    }
    const hdrTxt =
      lang === "zh"
        ? "🎯 主力三品种 Walk-Forward (60%样本内 / 40%样本外 · 含成本滑点) 专项调优参数包"
        : "🎯 Dedicated Walk-Forward Tuned Profiles (60% IS / 40% OOS · Cost + Slippage)";
    const applyTxt = lang === "zh" ? "应用并切换" : "Apply & Focus";
    const activeTxt = lang === "zh" ? "当前焦点" : "FOCUSED";
    wrap.innerHTML = `
      <div class="tuned-hdr">${hdrTxt}</div>
      <div class="tuned-grid">
        ${profiles
          .map((p) => {
            const isFoc = p.symbol === focusSymbol;
            const note = lang === "zh" ? p.tuning_note_zh : p.tuning_note_en;
            const micro = lang === "zh" ? p.micro_summary_zh : p.micro_summary_en;
            return `
              <div class="tuned-card ${isFoc ? "active" : ""}">
                <div class="tuned-top">
                  <span class="cyan">★ ${p.symbol} <span class="dim" style="font-size:9px;">${p.asset_class}</span></span>
                  <span class="tuned-badge">OOS WR ${p.wf_m5_oos_wr}% · PF ${p.wf_m5_oos_pf}</span>
                </div>
                <div class="tuned-kv">
                  M5: <strong class="emerald">${p.primary_alpha_m5}</strong> (Base ${p.wf_m5_baseline_oos_wr}%→${p.wf_m5_oos_wr}% · DD ${p.wf_m5_oos_dd}%)<br>
                  M1/Tick: <strong class="cyan">${p.primary_alpha_fast}</strong> (OOS WR ${p.wf_m1_oos_wr}% · PF ${p.wf_m1_oos_pf})<br>
                  ST ${p.supertrend_mult}x · KalQ ${p.kalman_q} · SL ${p.sl_atr_mult}/TP ${p.tp_atr_mult}ATR · BE +${p.be_trigger_r}R · Trail ${p.trail_atr_mult}ATR
                </div>
                <div class="tuned-note">${micro}<br>${note}</div>
                <div style="margin-top:auto;padding-top:4px;display:flex;justify-content:flex-end;">
                  <button class="mini-btn ${isFoc ? "emerald" : "cyan-btn"}" onclick="window.__applyTuned('${p.symbol}')">${isFoc ? activeTxt : applyTxt}</button>
                </div>
              </div>`;
          })
          .join("")}
      </div>`;
  }

  window.__applyTuned = async (sym) => {
    playHudChime(760, 0.08);
    await fetch(`/api/tuning/apply/${encodeURIComponent(sym)}`, { method: "POST" });
    focusSymbol = sym;
    alphaLabPeriod = "M5";
    document.querySelectorAll("#alpha-lab-prec-pills .prec-pill").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-aprec") === alphaLabPeriod);
    });
    renderTunedProfilesSection();
    await runAlphaExploration();
    await refreshCandles(sym, periodOverride);
  };

  async function openAlphaLabModal(per = null) {
    $("modal-alpha").classList.remove("hidden");
    alphaLabPeriod = per || (periodOverride !== "AUTO" ? periodOverride : "M5");
    $("alpha-lab-sym-lbl").textContent = `${focusSymbol || "USTECz"} · ${alphaLabPeriod}`;
    document.querySelectorAll("#alpha-lab-prec-pills .prec-pill").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-aprec") === alphaLabPeriod);
    });
    renderTunedProfilesSection();
    await runAlphaExploration();
  }

  async function runAlphaExploration() {
    const btn = $("btn-run-alpha-explore");
    btn.textContent = T("btn_exploring");
    $("alpha-lab-summary").innerHTML = `<span class="dim">${T("btn_exploring")} (${focusSymbol} · ${alphaLabPeriod})</span>`;
    try {
      const resp = await fetch(
        `/api/alpha/explore?symbol=${encodeURIComponent(focusSymbol || "USTECz")}&period=${encodeURIComponent(alphaLabPeriod)}`
      );
      const d = await resp.json();
      $("alpha-lab-sym-lbl").textContent = `${d.symbol} · ${d.period} (${d.bars_analyzed} bars)`;
      $("alpha-lab-summary").innerHTML = `
        <div class="pipe-title">
          <span>🏆 ${lang === "zh" ? "实证冠军策略" : "CHAMPION ALPHA"}: ${d.champion_alpha} (${d.period})</span>
          <span class="mono emerald">${lang === "zh" ? "胜率" : "WR"} ${d.win_rate_pct}% · OOS ${d.oos_win_rate_pct}% · PF ${d.profit_factor}</span>
        </div>
        <div class="pipe-meta">
          ${lang === "zh" ? "样本数" : "Bars"}: <strong>${d.bars_analyzed}</strong> ·
          ${lang === "zh" ? "已探索参数组合" : "Combos"}: <strong>${d.combos_tested}</strong> ·
          Sharpe: <strong>${d.sharpe}</strong> · MaxDD: <strong>-${d.max_dd_pct}%</strong> ·
          ${lang === "zh" ? "当前锁定模式" : "Active Selector"}: <strong class="cyan">${d.pinned_alpha}</strong>
        </div>`;

      const rows = d.leaderboard || [];
      const pinLbl = T("btn_pin_alpha");
      $("alpha-lab-table-wrap").innerHTML = `
        <table class="alpha-table">
          <thead>
            <tr>
              <th>${lang === "zh" ? "策略家族 / 指标体系" : "Alpha Strategy Family"}</th>
              <th>${lang === "zh" ? "全样本胜率" : "Win Rate"}</th>
              <th>${lang === "zh" ? "样本外胜率 (40%)" : "OOS WR"}</th>
              <th>${lang === "zh" ? "盈亏比 PF" : "Profit Factor"}</th>
              <th>Sharpe</th>
              <th>${lang === "zh" ? "净收益" : "Return"}</th>
              <th>${lang === "zh" ? "最大回撤" : "Max DD"}</th>
              <th>${lang === "zh" ? "交易数" : "Trades"}</th>
              <th>${lang === "zh" ? "操作" : "Action"}</th>
            </tr>
          </thead>
          <tbody>
            ${rows
              .map((r) => {
                const isChamp = r.is_champion;
                const isBase = r.alpha_name === "Baseline_EMA_RSI";
                const cls = isChamp ? "champ-row" : isBase ? "base-row" : "";
                return `
                  <tr class="${cls}">
                    <td><strong>${isChamp ? "🏆 " : ""}${r.alpha_name}</strong></td>
                    <td class="${r.win_rate_pct >= 55 ? "emerald" : r.win_rate_pct >= 45 ? "amber" : "coral"}"><strong>${r.win_rate_pct}%</strong></td>
                    <td class="${r.oos_win_rate_pct >= 55 ? "emerald" : "amber"}">${r.oos_win_rate_pct}%</td>
                    <td class="${r.profit_factor >= 1.2 ? "cyan" : ""}">${r.profit_factor}</td>
                    <td>${r.sharpe}</td>
                    <td class="${r.return_pct >= 0 ? "emerald" : "coral"}">${r.return_pct >= 0 ? "+" : ""}${r.return_pct}%</td>
                    <td class="coral">-${r.max_dd_pct}%</td>
                    <td>${r.trades}</td>
                    <td><button class="mini-btn cyan-btn" onclick="window.__pinAlpha('${r.alpha_name}')">${pinLbl}</button></td>
                  </tr>`;
              })
              .join("")}
          </tbody>
        </table>`;
    } finally {
      btn.textContent = T("btn_run_explore");
    }
  }

  window.__pinAlpha = async (alphaName) => {
    await fetch("/api/alpha/pin", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ alpha_name: alphaName }),
    });
    await runAlphaExploration();
    await refreshCandles(focusSymbol, periodOverride);
  };

  // ===== 10-MODULES PIPELINE MODAL =====
  async function openPipelineModal() {
    $("modal-pipeline").classList.remove("hidden");
    const resp = await fetch("/api/pipeline/health");
    const data = await resp.json();
    const m = data.modules || {};
    const mcp = data.mcp || {};
    const mt5 = mcp.mt5_terminal || {};
    const weights = m["05_skfolio"]?.result?.weights || {};
    const weightStr = Object.entries(weights)
      .slice(0, 8)
      .map(([k, v]) => `${k}: ${(v * 100).toFixed(1)}%`)
      .join(" · ");
    const vbtRuns = (m["07_vectorbt"]?.results || []).slice(0, 6);
    const vbtHtml = vbtRuns
      .map((r) => `${r.symbol}: Ret ${r.total_return_pct}% · Sharpe ${r.sharpe} · DD ${r.max_dd_pct}% · Trades ${r.trade_count}`)
      .join("<br>");
    const rows = m["03_duckdb"]?.row_counts || {};
    const rowStr = Object.entries(rows)
      .map(([k, v]) => `${k}=${v}`)
      .join(", ");

    $("pipeline-content").innerHTML = `
      <div class="pipe-card" style="border-color:rgba(45,212,191,0.35)">
        <div class="pipe-title"><span>MT5 MCP BRIDGE (100% MT5 MARKET DATA · ${data.open_charts_count} OPEN CHARTS)</span><span class="${mt5.connected ? "emerald" : "coral"}">${mt5.connected ? "CONNECTED" : "OFFLINE"}</span></div>
        <div class="pipe-meta">
          Terminal: <strong>${mt5.url}</strong> · Server: <strong>${mt5.server}</strong> (#${mt5.login}, ${mt5.account_type}) · Equity: <strong>${fmtUSD(mt5.equity_usd)}</strong> · Ping: ${mt5.ping_ms}ms<br>
          Active Pairs (${(data.active_symbols || []).length}): <strong>${(data.active_symbols || []).join(", ")}</strong><br>
          Algo Trading Toolbar: <strong>${mt5.experts_trade_allowed ? "ENABLED" : "LOCKED (SAFE)"}</strong> · MetaEditor (${mcp.metaeditor?.url}): ${mcp.metaeditor?.online ? "ONLINE" : "OFFLINE (optional)"}
        </div>
      </div>
      <div class="pipe-grid">
        <div class="pipe-card"><div class="pipe-title"><span>01 · TradingView Lightweight Charts</span><span class="emerald">ACTIVE</span></div><div class="pipe-meta">${m["01_lightweight_charts"]?.bundle}</div></div>
        <div class="pipe-card"><div class="pipe-title"><span>02 · APScheduler</span><span class="emerald">${m["02_apscheduler"]?.status?.toUpperCase()}</span></div><div class="pipe-meta">${(m["02_apscheduler"]?.jobs || []).map((j) => j.id).join(" · ")}</div></div>
        <div class="pipe-card"><div class="pipe-title"><span>03 · DuckDB Analytical Store</span><span class="emerald">ACTIVE</span></div><div class="pipe-meta">${rowStr}</div></div>
        <div class="pipe-card"><div class="pipe-title"><span>04 · QuantStats Analytics</span><span class="emerald">ACTIVE</span></div><div class="pipe-meta">Sharpe ${m["04_quantstats"]?.metrics?.sharpe} · Sortino ${m["04_quantstats"]?.metrics?.sortino} · MaxDD -${m["04_quantstats"]?.metrics?.max_drawdown_pct}% · WinRate ${m["04_quantstats"]?.metrics?.win_rate_pct}%</div></div>
        <div class="pipe-card"><div class="pipe-title"><span>05 · skfolio Portfolio Optimizer</span><span class="emerald">ACTIVE</span></div><div class="pipe-meta">${m["05_skfolio"]?.result?.method}<br>${weightStr}</div></div>
        <div class="pipe-card"><div class="pipe-title"><span>06 · TA-Lib + MT5 SuperTrend/筹码峰</span><span class="emerald">ACTIVE</span></div><div class="pipe-meta">${(m["06_talib"]?.assets_computed || []).length} MT5 symbols computed</div></div>
        <div class="pipe-card"><div class="pipe-title"><span>07 · VectorBT Backtester</span><span class="emerald">${m["07_vectorbt"]?.backtest_gate_passed ? "GATE PASSED" : "PENDING"}</span></div><div class="pipe-meta">${vbtHtml || "Running..."}</div></div>
        <div class="pipe-card"><div class="pipe-title"><span>08 · Freqtrade Strategy</span><span class="emerald">ACTIVE</span></div><div class="pipe-meta">${m["08_freqtrade"]?.strategy}<br>${m["08_freqtrade"]?.exported_path}</div></div>
        <div class="pipe-card"><div class="pipe-title"><span>09 · CCXT Adapter</span><span class="emerald">ACTIVE</span></div><div class="pipe-meta">v${m["09_ccxt"]?.version} · ${m["09_ccxt"]?.mode}</div></div>
        <div class="pipe-card"><div class="pipe-title"><span>10 · Cryptofeed / MT5 Tick Stream</span><span class="emerald">ACTIVE</span></div><div class="pipe-meta">${m["10_cryptofeed_stream"]?.mode} · ${m["10_cryptofeed_stream"]?.ticks_ingested} ticks</div></div>
      </div>`;
  }

  // ===== KRONOS × GEMINI PROBABILISTIC FORECAST MODULE =====
  const KR = {
    tf: ["M5", "M15", "H1"].includes(localStorage.getItem("grok_kr_tf")) ? localStorage.getItem("grok_kr_tf") : "M15",
    h: [24, 50, 100].includes(Number(localStorage.getItem("grok_kr_h"))) ? Number(localStorage.getItem("grok_kr_h")) : 100,
    viewKey: "",
    chart: null,
    candles: null,
    areas: {},
    lines: {},
    paths: [],
    priceLines: [],
    status: null,
    latest: null,
    backtest: null,
    busyPredict: false,
    busyBacktest: false,
    loadedKey: "",
    backendOk: null,
    nowTs: null,
    bracket: null,
    digitsMap: {},
    prevJobRunning: false,
    jev: null,
  };
  const KR_HIST_BARS = 512;
  const KR_UI_PATHS = 25;
  const KR_OUTER_OPAQUE = "#10242a"; // panel #0c1017 overlaid with teal @ 0.10

  const esc = (v) =>
    String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const num = (v) => (v === null || v === undefined || v === "" ? NaN : Number(v));
  const fin = (v) => Number.isFinite(num(v));
  const krSymbol = () => focusSymbol || latestState?.header?.focus_symbol || "XAUUSDz";
  const krKey = () => `${krSymbol()}|${KR.tf}`;
  const krErr = (d, status) => {
    const det = d?.detail ?? d?.error ?? d?.message;
    if (!det) return `HTTP ${status}`;
    return typeof det === "string" ? det : JSON.stringify(det).slice(0, 160);
  };

  function krTime(v) {
    if (v === null || v === undefined || v === "") return null;
    if (typeof v === "number") return v > 1e12 ? Math.floor(v / 1000) : Math.floor(v);
    const n = Number(v);
    if (Number.isFinite(n)) return krTime(n);
    const p = Date.parse(String(v).replace(" ", "T"));
    return Number.isFinite(p) ? Math.floor(p / 1000) : null;
  }

  function krDigits(sym, price) {
    const d = KR.digitsMap[sym];
    if (Number.isFinite(d)) return Math.min(5, Math.max(2, d));
    const p = Math.abs(Number(price || 0));
    return p >= 1000 ? 2 : p >= 10 ? 3 : 5;
  }

  function krNormalize(f) {
    if (!f) return null;
    const tfSec = { M1: 60, M5: 300, M15: 900, M30: 1800, H1: 3600, H4: 14400, D1: 86400 }[f.timeframe] || 900;
    const seen = new Set();
    const hist = (f.history_tail || [])
      .map((b) => ({ time: krTime(b.ts ?? b.time ?? b.t), open: num(b.open), high: num(b.high), low: num(b.low), close: num(b.close) }))
      .filter((b) => b.time && [b.open, b.high, b.low, b.close].every(Number.isFinite))
      .sort((a, b) => a.time - b.time)
      .filter((b) => (seen.has(b.time) ? false : seen.add(b.time)));
    const P = { p10: [], p25: [], p50: [], p75: [], p90: [] };
    const pc = f.percentiles;
    if (Array.isArray(pc)) pc.forEach((row) => Object.keys(P).forEach((k) => P[k].push(num(row?.[k]))));
    else if (pc && typeof pc === "object") Object.keys(P).forEach((k) => { P[k] = (pc[k] || []).map(num); });
    const paths = (f.sample_paths || [])
      .map((p) => (Array.isArray(p) ? p : p?.closes || []).map(num))
      .filter((a) => a.length);
    const futTs = (f.future_timestamps || []).map(krTime).filter(Boolean);
    let barSec = futTs.length >= 2 ? futTs[1] - futTs[0] : num(f.bar_seconds) || tfSec;
    if (!(barSec > 0)) barSec = tfSec;
    const lb = f.last_bar || {};
    const lastClose = num(f.last_close ?? lb.close);
    const n = P.p50.length || (paths[0] || []).length;
    return { hist, P, paths, barSec, lastClose, n };
  }

  function initKronosChart() {
    const el = $("kr-chart");
    if (!el || typeof LightweightCharts === "undefined") return;
    KR.chart = LightweightCharts.createChart(el, {
      layout: {
        background: { type: "solid", color: PAL.panel },
        textColor: "#8b9bb4",
        fontFamily: '"JetBrains Mono", "SF Mono", Menlo, monospace',
        fontSize: 10,
      },
      grid: {
        vertLines: { color: "rgba(255, 255, 255, 0.035)" },
        horzLines: { color: "rgba(255, 255, 255, 0.035)" },
      },
      crosshair: {
        mode: LightweightCharts.CrosshairMode.Normal,
        vertLine: { color: "rgba(45, 212, 191, 0.35)", width: 1, style: 2, labelBackgroundColor: "#182030" },
        horzLine: { color: "rgba(45, 212, 191, 0.35)", width: 1, style: 2, labelBackgroundColor: "#182030" },
      },
      rightPriceScale: {
        borderColor: "rgba(255, 255, 255, 0.07)",
        scaleMargins: { top: 0.1, bottom: 0.08 },
        entireTextOnly: true,
      },
      timeScale: { borderColor: "rgba(255, 255, 255, 0.07)", timeVisible: true, secondsVisible: false, rightOffset: 2 },
      width: el.clientWidth || 700,
      height: el.clientHeight || 360,
    });
    const quiet = { priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false };
    // Cone fill via stacked areas (painter's order): p90 outer → p75 inner → p25 restores outer → p10 erases to background
    const area = (c) =>
      KR.chart.addAreaSeries({ ...quiet, topColor: c, bottomColor: c, lineColor: "rgba(0,0,0,0)", lineVisible: false, lineWidth: 1 });
    KR.areas.p90 = area("rgba(45, 212, 191, 0.10)");
    KR.areas.p75 = area("rgba(45, 212, 191, 0.20)");
    KR.areas.p25 = area(KR_OUTER_OPAQUE);
    KR.areas.p10 = area(PAL.panel);
    KR.candles = KR.chart.addCandlestickSeries({
      upColor: PAL.emerald,
      downColor: PAL.coral,
      borderUpColor: PAL.emerald,
      borderDownColor: PAL.coral,
      wickUpColor: PAL.emerald,
      wickDownColor: PAL.coral,
      priceLineVisible: false,
      lastValueVisible: false,
      // Keep ENTRY / STOP / TARGET brackets inside the visible price range (no label hugging the pane edge)
      autoscaleInfoProvider: (orig) => {
        const res = orig();
        const b = KR.bracket;
        if (!res || !res.priceRange || !b) return res;
        return {
          ...res,
          priceRange: {
            minValue: Math.min(res.priceRange.minValue, b.lo),
            maxValue: Math.max(res.priceRange.maxValue, b.hi),
          },
        };
      },
    });
    for (let i = 0; i < KR_UI_PATHS; i++) {
      KR.paths.push(KR.chart.addLineSeries({ ...quiet, color: "rgba(160, 175, 205, 0.2)", lineWidth: 1, autoscaleInfoProvider: () => null }));
    }
    const line = (color, lineWidth, lineStyle) => KR.chart.addLineSeries({ ...quiet, color, lineWidth, lineStyle });
    KR.lines.p90 = line("rgba(45, 212, 191, 0.55)", 1, 2);
    KR.lines.p10 = line("rgba(45, 212, 191, 0.55)", 1, 2);
    KR.lines.p75 = line("rgba(45, 212, 191, 0.8)", 1, 0);
    KR.lines.p25 = line("rgba(45, 212, 191, 0.8)", 1, 0);
    KR.lines.p50 = line(PAL.accent, 3, 0);

    if (typeof KR.candles.attachPrimitive === "function") {
      krIctPrimitive = new IctSmcPrimitive({ isKronos: true });
      KR.candles.attachPrimitive(krIctPrimitive);
    }

    new ResizeObserver(() => {
      if (KR.chart && el.clientWidth > 20) {
        KR.chart.applyOptions({ width: el.clientWidth, height: el.clientHeight || 360 });
        requestAnimationFrame(positionKronosZone);
      }
    }).observe(el);
    KR.chart.timeScale().subscribeVisibleLogicalRangeChange((r) => {
      requestAnimationFrame(positionKronosZone);
      if (!r || KR.programmatic || !KR.totalBars) return;
      KR.panned = r.to < KR.totalBars - 2;
      $("kr-btn-latest").classList.toggle("hidden", !KR.panned);
    });
  }

  function positionKronosZone() {
    const zone = $("kr-future-zone");
    if (!zone) return;
    if (!KR.chart || KR.nowTs === null) {
      zone.classList.add("hidden");
      positionKronosLineTags();
      return;
    }
    const x = KR.chart.timeScale().timeToCoordinate(KR.nowTs);
    const psw = KR.chart.priceScale("right").width();
    const w = $("kr-chart").clientWidth;
    if (x === null || x < 0 || x > w - psw) {
      zone.classList.add("hidden");
      return;
    }
    const zw = Math.max(0, w - psw - x);
    zone.classList.remove("hidden");
    zone.style.left = `${Math.round(x)}px`;
    zone.style.width = `${Math.round(zw)}px`;
    zone.style.bottom = `${KR.chart.timeScale().height()}px`;
    const tag = zone.querySelector(".kr-zone-tag");
    if (tag) tag.style.display = zw > tag.scrollWidth + 34 ? "" : "none";
    positionKronosLineTags();
  }

  // In-pane ENTRY / STOP / TARGET tags (axis labels disabled so they never collide with price ticks)
  function positionKronosLineTags() {
    const tags = { tp: $("kr-tag-tp"), entry: $("kr-tag-entry"), sl: $("kr-tag-sl") };
    const lv = KR.levels || {};
    const h = $("kr-chart").clientHeight - (KR.chart ? KR.chart.timeScale().height() : 26);
    const placed = [];
    ["tp", "entry", "sl"].forEach((k) => {
      const el = tags[k];
      if (!el) return;
      const p = lv[k];
      const y = KR.chart && KR.nowTs !== null && fin(p) ? KR.candles.priceToCoordinate(num(p)) : null;
      if (y === null || y < 8 || y > h - 8) {
        el.classList.add("hidden");
        return;
      }
      let yy = y;
      placed.forEach((py) => { if (Math.abs(yy - py) < 16) yy = py + (yy >= py ? 16 : -16); });
      placed.push(yy);
      el.textContent = `${k === "tp" ? "TARGET" : k === "sl" ? "STOP" : "ENTRY"} ${fmtPrice(p, KR.levelDigits || 2)}`;
      el.style.top = `${Math.round(yy)}px`;
      el.classList.remove("hidden");
    });
  }

  async function renderKronosChart(resp) {
    const emptyEl = $("kr-chart-empty");
    const f = resp?.forecast;
    const s = resp?.signal || {};
    const N = krNormalize(f);
    const clear = () => {
      emptyEl.classList.remove("hidden");
      KR.nowTs = null;
      KR.bracket = null;
      KR.levels = {};
      KR.lastBar = null;
      KR.ctxView = null;
      KR.totalBars = 0;
      KR.panned = false;
      $("kr-btn-latest").classList.add("hidden");
      latestKrIct = null;
      if (krIctPrimitive) krIctPrimitive.setData(null, [], false, ictCfg);
      renderKrIctChip(null);
      if (KR.chart) {
        KR.priceLines.forEach((pl) => KR.candles.removePriceLine(pl));
        KR.priceLines = [];
        [KR.candles, ...Object.values(KR.areas), ...Object.values(KR.lines), ...KR.paths].forEach((sr) => sr.setData([]));
      }
      positionKronosZone();
    };
    if (!KR.chart || !N || !N.n) return clear();

    let hist = N.hist;
    if (hist.length < 10) {
      try {
        const r = await fetch(`/api/candles/${encodeURIComponent(resp.symbol)}?limit=${KR_HIST_BARS + 20}&period=${encodeURIComponent(resp.timeframe || KR.tf)}`);
        if (r.ok) {
          const d = await r.json();
          if (Number.isFinite(Number(d.digits))) KR.digitsMap[resp.symbol] = Number(d.digits);
          hist = (d.candles || []).map((b) => ({ ...b, time: krTime(b.time) })).filter((b) => b.time);
        }
      } catch (_) {}
    }
    hist = hist.slice(-KR_HIST_BARS);
    if (!hist.length) return clear();

    const last = hist[hist.length - 1];
    const anchorT = last.time;
    const anchorV = Number.isFinite(N.lastClose) ? N.lastClose : last.close;
    const ft = Array.from({ length: N.n }, (_, i) => anchorT + N.barSec * (i + 1));
    const ser = (arr) => [
      { time: anchorT, value: anchorV },
      ...arr.slice(0, N.n).map((v, i) => ({ time: ft[i], value: v })).filter((p) => Number.isFinite(p.value)),
    ];

    const dig = krDigits(resp.symbol, anchorV);
    const priceFormat = { type: "price", precision: dig, minMove: Number((1 / Math.pow(10, dig)).toFixed(dig)) };
    [KR.candles, ...Object.values(KR.areas), ...Object.values(KR.lines), ...KR.paths].forEach((sr) => sr.applyOptions({ priceFormat }));

    const brk = s.direction && s.direction !== "NONE" ? [s.take_profit, s.entry, s.stop_loss].filter(fin).map(num) : [];
    KR.bracket = brk.length ? { lo: Math.min(...brk), hi: Math.max(...brk) } : null;

    KR.candles.setData(hist);
    const lb = hist[hist.length - 1];
    KR.lastBar = { time: lb.time, open: lb.open, high: lb.high, low: lb.low, close: lb.close };
    KR.lastBarSym = resp.symbol;
    ["p90", "p75", "p25", "p10"].forEach((k) => KR.areas[k].setData(N.P[k].length ? ser(N.P[k]) : []));
    ["p90", "p75", "p25", "p10", "p50"].forEach((k) => KR.lines[k].setData(N.P[k].length ? ser(N.P[k]) : []));
    KR.paths.forEach((sr, i) => sr.setData(N.paths[i] ? ser(N.paths[i]) : []));

    KR.priceLines.forEach((pl) => KR.candles.removePriceLine(pl));
    KR.priceLines = [];
    const addPL = (price, color, title) => {
      if (!fin(price)) return;
      KR.priceLines.push(
        KR.candles.createPriceLine({ price: num(price), color, lineWidth: 1, lineStyle: 2, axisLabelVisible: false, title })
      );
    };
    KR.levels = s.direction && s.direction !== "NONE" ? { tp: s.take_profit, entry: s.entry, sl: s.stop_loss } : {};
    KR.levelDigits = dig;
    if (s.direction && s.direction !== "NONE") {
      addPL(s.take_profit, PAL.emerald, "TARGET");
      addPL(s.entry, "#d1d4dc", "ENTRY");
      addPL(s.stop_loss, PAL.coral, "STOP");
    }

    KR.nowTs = anchorT;
    const krIct = resp.ict && resp.ict.ok !== false ? resp.ict : f.ict && f.ict.ok !== false ? f.ict : null;
    latestKrIct = krIct;
    if (krIctPrimitive) {
      krIctPrimitive.setData(krIct, hist, ictCfg.master && ictCfg.kronos, ictCfg);
    }
    renderKrIctChip(krIct);
    const vk = `${resp.symbol}|${resp.timeframe}|${N.n}`;
    KR.totalBars = hist.length + N.n;
    KR.ctxView = { total: KR.totalBars, n: N.n };
    if (vk !== KR.viewKey || !KR.panned) {
      // Initial / follow-latest view: recent context + full forecast horizon. If the user has panned back into
      // history, live forecast refreshes keep their pan/zoom untouched.
      KR.viewKey = vk;
      krSetLatestView();
    }
    emptyEl.classList.add("hidden");
    requestAnimationFrame(positionKronosZone);
  }

  function krSetLatestView() {
    if (!KR.chart || !KR.ctxView) return;
    const { total, n } = KR.ctxView;
    const ctxBars = Math.max(60, Math.round(n * 1.4));
    KR.programmatic = true;
    KR.chart.timeScale().setVisibleLogicalRange({ from: Math.max(0, total - n - ctxBars), to: total + 1 });
    KR.panned = false;
    $("kr-btn-latest").classList.add("hidden");
    setTimeout(() => { KR.programmatic = false; }, 80);
  }

  function krFlash() {
    const w = document.querySelector(".kr-chart-wrap");
    if (!w) return;
    w.classList.remove("kr-chart-flash");
    void w.offsetWidth;
    w.classList.add("kr-chart-flash");
  }

  // Realtime: WS-pushed Kronos auto-predict updates (dedicated `kronos_update` push or 1s-state `kronos_live` meta)
  function krOnLiveUpdate(meta, full) {
    if (!meta && !full) return;
    const m = meta || {};
    if (m.auto_predict && KR.status) {
      KR.status.auto_predict = { ...(KR.status.auto_predict || {}), ...m.auto_predict };
    }
    if (m.trigger_reason) KR.lastTrigger = m.trigger_reason;
    const sym = m.symbol || full?.symbol;
    const tf = m.timeframe || full?.timeframe;
    if ((sym && sym !== krSymbol()) || (tf && tf !== KR.tf)) {
      renderKronosLive();
      return;
    }
    const pid = m.prediction_id || full?.prediction_id;
    if (!pid || (KR.latest && KR.latest.prediction_id === pid)) {
      renderKronosLive();
      return;
    }
    if (KR.busyPredict) return;
    if (full && full.forecast) {
      renderKronosPanel({ symbol: sym, timeframe: tf, ...full });
      krFlash();
      renderKronosLive();
      return;
    }
    if (KR.liveFetchPending) return;
    KR.liveFetchPending = true;
    loadKronosLatest(false).finally(() => {
      KR.liveFetchPending = false;
      renderKronosLive();
    });
  }

  function krAge() {
    const ts = KR.latest?.forecast?.generated_at || KR.status?.auto_predict?.last_run_at;
    if (!ts) return null;
    const t = Date.parse(String(ts));
    return Number.isFinite(t) ? Math.max(0, Math.round((Date.now() - t) / 1000)) : null;
  }

  function renderKronosLive() {
    const pill = $("kr-live-pill");
    if (!pill) return;
    const ap = KR.status?.auto_predict;
    const stEl = $("kr-live-state");
    const trEl = $("kr-live-trigger");
    if (!ap) {
      pill.className = "kr-live-pill";
      stEl.textContent = KR.backendOk === false ? "OFF" : "--";
      trEl.classList.add("hidden");
      $("kr-live-age").textContent = "";
      return;
    }
    pill.className = `kr-live-pill ${ap.enabled ? "on" : ""} ${ap.enabled && ap.running ? "running" : ""}`.trim();
    stEl.textContent = ap.enabled ? `ON · ${ap.interval_seconds ?? 15}s` : "OFF";
    pill.title = `auto_predict · ${ap.symbol || ""} ${ap.timeframe || ""} · pred_len ${ap.pred_len ?? "--"} · runs ${ap.run_count ?? 0}${ap.last_error ? ` · ⚠ ${ap.last_error}` : ""}`;
    const trig = KR.lastTrigger || ap.last_trigger;
    if (ap.enabled && trig) {
      const map = T("kr_trig");
      trEl.textContent = map[trig] || String(trig).replace(/_/g, " ").toUpperCase();
      trEl.classList.remove("hidden");
    } else {
      trEl.classList.add("hidden");
    }
    krTickAge();
  }

  function krTickAge() {
    const el = $("kr-live-age");
    if (!el) return;
    const ap = KR.status?.auto_predict;
    const age = krAge();
    el.textContent = ap && ap.enabled && age !== null ? T("kr_ago")(age) : "";
  }

  async function toggleKronosAuto() {
    const ap = KR.status?.auto_predict;
    const next = !(ap && ap.enabled);
    await postKronosAuto({ enabled: next, symbol: krSymbol(), timeframe: KR.tf, pred_len: KR.h });
    showToast(next ? (lang === "zh" ? "LIVE 自动预测已开启" : "Live auto-predict ON") : (lang === "zh" ? "LIVE 自动预测已关闭" : "Live auto-predict OFF"), next ? "info" : "warn");
  }

  async function postKronosAuto(body) {
    try {
      const r = await fetch("/api/kronos/auto", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const d = await r.json().catch(() => ({}));
      if (!r.ok || d.ok === false) {
        showToast(`Auto: ${krErr(d, r.status)}`, "err");
        return;
      }
      if (KR.status) KR.status.auto_predict = d.auto_predict || d;
      renderKronosLive();
    } catch (e) {
      showToast(`Auto: ${e.message}`, "err");
    }
  }

  // Keep the backend live loop tracking the symbol / timeframe / horizon the user is viewing
  function krSyncAuto() {
    const ap = KR.status?.auto_predict;
    if (!ap || !ap.enabled) return;
    if (ap.timeframe === KR.tf && Number(ap.pred_len) === KR.h && (!ap.symbol || ap.symbol === krSymbol())) return;
    postKronosAuto({ timeframe: KR.tf, pred_len: KR.h, symbol: "" });
  }

  function drawKronosShadowSpark(rows) {
    const c = setupHiDPI($("kr-sh-spark"));
    if (!c) return;
    const { ctx, w, h } = c;
    ctx.clearRect(0, 0, w, h);
    const closed = rows
      .filter((t) => ["HIT_TP", "HIT_SL", "EXPIRED"].includes(String(t.status || "").toUpperCase()) && fin(t.simulated_r ?? t.r_multiple))
      .sort((a, b) => String(a.ts_close ?? a.ts_open ?? "").localeCompare(String(b.ts_close ?? b.ts_open ?? "")));
    let cum = 0;
    const pts = [0, ...closed.map((t) => (cum += num(t.simulated_r ?? t.r_multiple)))];
    const mn = Math.min(...pts, -1);
    const mx = Math.max(...pts, 1);
    const mapY = (v) => h - 5 - ((v - mn) / (mx - mn)) * (h - 20);
    ctx.strokeStyle = "rgba(255,255,255,0.1)";
    ctx.setLineDash([2, 3]);
    ctx.beginPath();
    ctx.moveTo(0, mapY(0));
    ctx.lineTo(w, mapY(0));
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.font = "600 9px 'JetBrains Mono', monospace";
    ctx.textAlign = "left";
    ctx.fillStyle = PAL.text2;
    ctx.fillText(lang === "zh" ? `累计 R 曲线 · 已平仓 ${closed.length}` : `CUMULATIVE R · ${closed.length} CLOSED`, 4, 10);
    if (pts.length < 2) {
      ctx.textAlign = "right";
      ctx.fillStyle = PAL.dim;
      ctx.fillText(lang === "zh" ? "等待信号在后续 K 线上平仓" : "awaiting closed signals", w - 4, 10);
      return;
    }
    ctx.beginPath();
    pts.forEach((v, i) => {
      const x = (i / (pts.length - 1)) * (w - 8) + 4;
      if (i === 0) ctx.moveTo(x, mapY(v));
      else ctx.lineTo(x, mapY(v));
    });
    ctx.strokeStyle = cum >= 0 ? PAL.emerald : PAL.coral;
    ctx.lineWidth = 1.8;
    ctx.stroke();
  }

  function renderKronosShadow(sum, trades) {
    const S = sum || {};
    const sp = $("kr-sh-summary");
    sp.textContent = `${S.total ?? 0} · TP ${S.hit_tp ?? 0} / SL ${S.hit_sl ?? 0}`;
    sp.className = `ai-pill mono ${num(S.total_r) > 0 ? "bull" : num(S.total_r) < 0 ? "bear" : ""}`;
    const L = T("kr_sh_kpis");
    const wr = fin(S.win_rate_pct) ? `${num(S.win_rate_pct).toFixed(1)}%` : "--";
    const tr = fin(S.total_r) ? `${num(S.total_r) >= 0 ? "+" : ""}${num(S.total_r).toFixed(2)}R` : "--";
    $("kr-sh-kpis").innerHTML = `
      <div><span>${L.total}</span><strong>${S.total ?? 0}</strong></div>
      <div><span>${L.open}</span><strong class="cyan">${S.open ?? 0}</strong></div>
      <div><span>${L.wr}</span><strong class="${num(S.win_rate_pct) >= 50 ? "emerald" : "amber"}">${wr}</strong></div>
      <div><span>${L.r}</span><strong class="${num(S.total_r) >= 0 ? "emerald" : "coral"}">${tr}</strong></div>`;
    const list = $("kr-sh-list");
    const rows = Array.isArray(trades) ? trades.slice(0, 30) : [];
    drawKronosShadowSpark(rows);
    if (!rows.length) {
      list.innerHTML = `<div class="empty-pos">${T("kr_sh_empty")}</div>`;
      return;
    }
    list.innerHTML = rows
      .map((t) => {
        const ts = String(t.ts_open ?? t.created_at ?? t.opened_at ?? t.timestamp ?? "").replace("T", " ");
        const dir = String(t.direction ?? t.side ?? "").toUpperCase();
        const st = String(t.status ?? "OPEN").toUpperCase();
        const r = num(t.simulated_r ?? t.r_multiple ?? t.realized_r ?? t.r);
        const sym = t.symbol ?? "";
        const ep = t.entry_price ?? t.entry;
        const dg = krDigits(sym, ep);
        const entry = fin(ep) ? fmtPrice(ep, dg) : "--";
        const slp = t.sl_price ?? t.stop_loss;
        const tpp = t.tp_price ?? t.take_profit;
        const full = `${ts.slice(0, 19)} · ${t.decision ?? ""} ${dir} ${sym} ${t.timeframe ?? ""} @ ${entry} · SL ${fin(slp) ? fmtPrice(slp, dg) : "--"} · TP ${fin(tpp) ? fmtPrice(tpp, dg) : "--"} · ${st}${fin(t.bars_elapsed) ? ` · ${t.bars_elapsed}/${t.horizon_bars ?? ""} bars` : ""}`;
        return `
          <div class="kr-sh-row" title="${esc(full)}">
            <span class="dim">${esc(ts.slice(5, 16) || "--")}</span>
            <span class="${dir === "LONG" || dir === "BUY" ? "emerald" : dir ? "coral" : "dim"}">${esc(dir || "--")}</span>
            <span>${esc(sym)} @ ${esc(entry)}</span>
            <span class="kr-sh-status ${esc(st)}">${esc(st)}</span>
            <span class="${r > 0 ? "emerald" : r < 0 ? "coral" : "dim"}" style="text-align:right">${st === "OPEN" && fin(t.bars_elapsed) ? `${t.bars_elapsed}/${t.horizon_bars ?? 24}b` : Number.isFinite(r) ? `${r >= 0 ? "+" : ""}${r.toFixed(2)}R` : "--"}</span>
          </div>`;
      })
      .join("");
  }

  function renderKronosPanel(resp) {
    KR.latest = resp || null;
    const has = Boolean(resp && resp.has_data !== false && resp.forecast);
    const f = has ? resp.forecast : {};
    const s = has ? resp.signal || {} : {};
    const g = has ? resp.gemini || {} : {};
    const sym = resp?.symbol || krSymbol();
    const tf = resp?.timeframe || KR.tf;

    const meta = [`${sym} · ${tf}`];
    const fpl = num(f.pred_len) || (Array.isArray(f.future_timestamps) ? f.future_timestamps.length : NaN);
    const predLen = has && Number.isFinite(fpl) && fpl > 0 ? fpl : KR.h;
    $("kr-badge-in").textContent = T("kr_badge_in")(num(f.input_bars ?? f.context_bars) || 512);
    $("kr-badge-out").textContent = T("kr_badge_out")(predLen);
    $("kr-badge-paths").textContent = T("kr_badge_paths")(num(f.n_samples) || 100);
    $("kr-zone-tag").textContent = T("kr_zone_tag")(predLen);
    if (has && Array.isArray(f.history_tail)) meta.push(`${f.history_tail.length} bars`);
    if (has && f.generated_at) meta.push(String(f.generated_at).replace("T", " ").slice(0, 19));
    if (has && fin(f.inference_ms ?? f.latency_ms)) meta.push(`${Math.round(num(f.inference_ms ?? f.latency_ms))}ms ${f.device || ""}`.trim());
    $("kr-sym-hdr").textContent = meta.join(" · ");

    const cons = f.consensus || s.consensus || "--";
    const cp = $("kr-consensus");
    cp.textContent = cons;
    cp.className = `ai-pill mono ${cons === "TREND_BULL" ? "bull" : cons === "TREND_BEAR" ? "bear" : cons === "EXTREME_VOL_SKIP" ? "warn" : ""}`;

    const pUp = fin(f.bull_path_ratio) ? num(f.bull_path_ratio) : fin(f.bullish_pct) ? num(f.bullish_pct) / 100 : NaN;
    const pupEl = $("kr-pup");
    pupEl.textContent = Number.isFinite(pUp) ? `${(pUp * 100).toFixed(0)}%` : "--";
    pupEl.className = pUp >= 0.58 ? "emerald" : pUp <= 0.42 ? "coral" : "";

    const dir = s.direction || "--";
    const dirEl = $("kr-dir");
    dirEl.textContent = dir;
    dirEl.className = dir === "LONG" ? "emerald" : dir === "SHORT" ? "coral" : "dim";

    const ev = num(s.net_ev_r ?? s.expected_r);
    const evEl = $("kr-ev");
    evEl.textContent = Number.isFinite(ev) ? `${ev >= 0 ? "+" : ""}${ev.toFixed(2)}R` : "--";
    evEl.className = ev >= 0.15 ? "emerald" : ev < 0 ? "coral" : "amber";

    const ptp = num(s.p_tp_before_sl);
    $("kr-ptp").textContent = Number.isFinite(ptp) ? `${(ptp * (ptp <= 1 ? 100 : 1)).toFixed(0)}%` : "--";

    const n = num(s.n_samples ?? f.n_samples) || 100;
    const tpC = num(s.tp_first_count);
    const slC = num(s.sl_first_count);
    const ntC = fin(s.neither_count) ? num(s.neither_count) : Number.isFinite(tpC) && Number.isFinite(slC) ? n - tpC - slC : NaN;
    const setBar = (barId, cntId, c) => {
      $(barId).style.width = Number.isFinite(c) ? `${Math.max(0, Math.min(100, (c / n) * 100))}%` : "0%";
      $(cntId).textContent = Number.isFinite(c) ? `${c} / ${n}` : `-- / ${n}`;
    };
    setBar("kr-bar-tp", "kr-cnt-tp", tpC);
    setBar("kr-bar-sl", "kr-cnt-sl", slC);
    setBar("kr-bar-nt", "kr-cnt-nt", ntC);

    const dg = krDigits(sym, s.entry ?? f.last_close);
    const px = (v) => (fin(v) ? fmtPrice(v, dg) : "--");
    $("kr-lv-entry").textContent = px(s.entry);
    $("kr-lv-sl").textContent = px(s.stop_loss);
    $("kr-lv-tp").textContent = px(s.take_profit);
    $("kr-lv-rr").textContent = fin(s.rr_ratio) ? `1:${num(s.rr_ratio).toFixed(2)}` : "--";

    const dec = g.decision || s.decision || s.quant_decision || "--";
    const decEl = $("kr-gm-decision");
    decEl.textContent = dec;
    decEl.className = `kr-decision mono ${["EXECUTE", "REDUCE_SIZE", "SKIP"].includes(dec) ? dec : ""}`;
    const size = num(g.size_multiplier ?? s.size_multiplier ?? s.risk_multiplier);
    $("kr-gm-size").textContent = Number.isFinite(size) ? `${size.toFixed(2)}×` : "--";
    const conf = num(g.confidence);
    const s1cut = g.source === "jev_s1_short_circuit";
    $("kr-gm-conf").textContent = Number.isFinite(conf) && !s1cut ? `${Math.round(conf)}/100` : "--";
    $("kr-gm-conf-bar").style.width = Number.isFinite(conf) && !s1cut ? `${Math.max(0, Math.min(100, conf))}%` : "0%";
    $("kr-gm-inval").textContent = px(g.invalidation_price ?? s.invalidation_price);

    const src = $("kr-gm-source");
    if (g.source === "gemini_live") {
      src.textContent = "GEMINI LIVE";
      src.className = "ai-pill mono bull";
    } else if (g.source === "jev_s1_short_circuit") {
      src.textContent = "S2 SHORT-CIRCUITED";
      src.className = "ai-pill mono warn";
    } else if (g.source === "quant_fallback") {
      src.textContent = "QUANT FALLBACK";
      src.className = "ai-pill mono warn";
    } else {
      src.textContent = KR.status?.gemini?.configured ? "GEMINI READY" : "--";
      src.className = "ai-pill mono";
    }

    const joinTxt = (v) => (Array.isArray(v) ? v.filter(Boolean).join(lang === "zh" ? "；" : "; ") : v || "");
    const thesis =
      joinTxt(lang === "zh" ? g.thesis_zh : g.thesis_en) ||
      joinTxt(lang === "zh" ? s.reasons_zh : s.reasons) ||
      joinTxt(s.reason) ||
      (has ? "--" : T("kr_empty"));
    $("kr-gm-thesis").textContent = thesis;
    const risk = joinTxt(lang === "zh" ? g.risk_notes_zh : g.risk_notes_en);
    $("kr-gm-risk").textContent = [risk ? `⚠ ${risk}` : "", g.error ? `Gemini: ${g.error}` : ""].filter(Boolean).join("  ·  ");
    const gmMeta = [g.model_used || KR.status?.gemini?.model || "", num(g.latency_ms) > 0 ? `${Math.round(num(g.latency_ms))}ms` : ""].filter(Boolean);
    $("kr-gm-model").textContent = gmMeta.length ? gmMeta.join(" · ") : "--";

    renderKronosTelegram(resp?.telegram);
    if (has && resp.jev) KR.jev = { key: `${sym}|${tf}`, data: resp.jev };
    renderKronosJev(has && resp.jev ? resp.jev : KR.jev && KR.jev.key === `${sym}|${tf}` ? KR.jev.data : null);
    renderKronosShadow(resp?.shadow_summary || KR.status?.shadow, resp?.shadow_trades);
    renderKronosChart(has ? resp : null);
  }

  // ===== JEV SYSTEM-1 FAST CALIBRATED JUDGE =====
  const krFmtLat = (lat) => (Number.isFinite(lat) ? `${lat < 1 ? lat.toFixed(2) : lat < 10 ? lat.toFixed(1) : Math.round(lat)} ms` : "--");
  const pct01 = (v) => {
    const n = num(v);
    if (!Number.isFinite(n)) return NaN;
    return n > 1.0001 ? n / 100 : n;
  };

  function krPickProbs(obj, keys) {
    const out = {};
    keys.forEach((k) => {
      out[k] = pct01(obj?.[k] ?? obj?.[k.toUpperCase()]);
    });
    return out;
  }

  function renderKronosJev(j) {
    const has = Boolean(j && (j.verdict || j.probs || j.recommended_action));
    const J = has ? j : {};
    const vEl = $("kr-jev-verdict");
    const verdict = J.verdict || "--";
    vEl.textContent = verdict;
    vEl.className = `kr-decision mono ${["FAST_PASS", "ESCALATE_S2", "FAST_VETO"].includes(verdict) ? verdict : ""}`;

    const act = J.recommended_action || "--";
    const aEl = $("kr-jev-action");
    const pv = krPickProbs(J.probs, ["long", "short", "wait"]);
    const sorted = [pv.long, pv.short, pv.wait].filter(Number.isFinite).sort((a, b) => b - a);
    const margin = sorted.length >= 2 ? (sorted[0] - sorted[1]) * 100 : NaN;
    aEl.innerHTML = has && Number.isFinite(margin) && margin < 5
      ? `${esc(act)} <span class="dim" title="top-2 margin">Δ${margin.toFixed(1)}pt</span>`
      : esc(act);
    aEl.className = act === "LONG" ? "emerald" : act === "SHORT" ? "coral" : "";
    $("kr-jev-conf-lbl").textContent = (J.confidence_kind ? J.confidence_kind === "veto" : verdict === "FAST_VETO") ? T("kr_jev_veto_conf") : T("kr_conf");
    const conf = pct01(J.confidence);
    $("kr-jev-conf").textContent = Number.isFinite(conf) ? `${Math.round(conf * 100)}/100` : "--";
    const q = pct01(J.signal_quality_pct ?? J.signal_quality);
    const qEl = $("kr-jev-quality");
    qEl.textContent = Number.isFinite(q) ? `${Math.round(q * 100)}%` : "--";
    qEl.className = q >= 0.68 ? "emerald" : q < 0.4 ? "coral" : Number.isFinite(q) ? "amber" : "";

    const p = krPickProbs(J.probs, ["long", "short", "wait"]);
    const tot = [p.long, p.short, p.wait].filter(Number.isFinite).reduce((a, b) => a + b, 0);
    const w = (v) => (Number.isFinite(v) && tot > 0 ? (v / tot) * 100 : 0);
    $("kr-jev-p-long").style.width = `${w(p.long)}%`;
    $("kr-jev-p-short").style.width = `${w(p.short)}%`;
    $("kr-jev-p-wait").style.width = `${w(p.wait)}%`;
    const lbl = (v) => (Number.isFinite(v) ? `${Math.round(v * 100)}%` : "--");
    $("kr-jev-l-long").textContent = `LONG ${lbl(p.long)}`;
    $("kr-jev-l-short").textContent = `SHORT ${lbl(p.short)}`;
    $("kr-jev-l-wait").textContent = `WAIT ${lbl(p.wait)}`;

    const rk = ["clean_trend", "mean_rev", "chop_trap", "tail_risk"];
    const rp = krPickProbs(J.regime_probs, rk);
    const rColors = { clean_trend: PAL.emerald, mean_rev: PAL.sky, chop_trap: PAL.amber, tail_risk: PAL.coral };
    const rNames = T("kr_jev_regimes");
    const best = rk.reduce((b, k) => (Number.isFinite(rp[k]) && (!Number.isFinite(rp[b]) || rp[k] > rp[b]) ? k : b), rk[0]);
    $("kr-jev-regimes").innerHTML = rk
      .map((k) => {
        const v = rp[k];
        return `<div class="kr-jev-reg ${has && k === best && Number.isFinite(v) ? "top" : ""}" title="${esc(rNames[k])} ${lbl(v)}">
          <div class="kr-jev-reg-top"><span>${esc(rNames[k])}</span><strong>${lbl(v)}</strong></div>
          <div class="kr-jev-reg-track"><div class="kr-jev-reg-fill" style="width:${Number.isFinite(v) ? Math.max(0, Math.min(100, v * 100)) : 0}%;background:${rColors[k]}"></div></div>
        </div>`;
      })
      .join("");

    const src = $("kr-jev-source");
    if (J.source === "jev_live") {
      src.textContent = "JEV LIVE";
      src.className = "ai-pill mono bull";
    } else if (J.source) {
      src.textContent = "LOCAL FALLBACK";
      src.className = "ai-pill mono warn";
    } else {
      const st = KR.status?.jev;
      src.textContent = st ? (st.configured ? "JEV READY" : "LOCAL FALLBACK") : "--";
      src.className = `ai-pill mono ${st && !st.configured ? "warn" : ""}`;
    }
    src.title = [J.model_used, J.error].filter(Boolean).join(" · ");
    const lat = num(J.latency_ms);
    $("kr-jev-latency").textContent = krFmtLat(lat);

    $("kr-gm-s2cut").classList.toggle("hidden", !J.short_circuited_s2 || $("kr-gm-source").textContent === "S2 SHORT-CIRCUITED");

    const sum = lang === "zh" ? J.summary_zh : J.summary_en;
    const sEl = $("kr-jev-summary");
    sEl.textContent = [sum || "", J.error ? `⚠ ${J.error}` : ""].filter(Boolean).join("  ·  ");
    const cb = Array.isArray(J.criteria_breakdown)
      ? J.criteria_breakdown
          .map((c) =>
            typeof c === "string"
              ? c
              : [c.name ?? c.criterion ?? c.key, c.value ?? c.prob ?? c.score, c.note ?? c.detail].filter((x) => x !== undefined && x !== null).join(": ")
          )
          .join("\n")
      : "";
    sEl.title = cb;
  }

  async function runKronosJev() {
    const sym = krSymbol();
    const tf = KR.tf;
    const btn = $("kr-btn-jev");
    btn.disabled = true;
    const t0 = performance.now();
    try {
      const r = await fetch("/api/kronos/jev/judge", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ symbol: sym, timeframe: tf }),
      });
      const d = await r.json().catch(() => ({}));
      if (!r.ok || d.ok === false) {
        showToast(`JEV: ${krErr(d, r.status)}`, "err");
        return;
      }
      if (sym !== krSymbol() || tf !== KR.tf) return;
      const j = d.jev || d.result || d;
      KR.jev = { key: `${sym}|${tf}`, data: j };
      renderKronosJev(j);
      showToast(`JEV ${sym} ${tf} → ${j.verdict || "--"} · ${j.recommended_action || "--"} · ${krFmtLat(fin(j.latency_ms) ? num(j.latency_ms) : performance.now() - t0)}`, j.verdict === "FAST_VETO" ? "warn" : "info");
    } catch (e) {
      showToast(`JEV: ${e.message || "network error"}`, "err");
    } finally {
      btn.disabled = false;
    }
  }

  async function testKronosJev() {
    const msgEl = $("kr-cfg-msg");
    try {
      const r = await fetch("/api/kronos/jev/test", { method: "POST" });
      const d = await r.json().catch(() => ({}));
      const ok = r.ok && d.ok;
      const lat = num(d.latency_ms);
      const txt = ok
        ? `JEV ✓ ${d.model || d.model_used || ""}${Number.isFinite(lat) ? ` · ${Math.round(lat)}ms` : ""}`.trim()
        : `JEV ✕ ${krErr(d, d.status_code || r.status)}`;
      showToast(txt, ok ? "info" : "err");
      if (msgEl) msgEl.textContent = txt;
    } catch (e) {
      showToast(`JEV ✕ ${e.message}`, "err");
    }
    loadKronosStatus();
  }

  function renderKronosTelegram(lastTg) {
    const el = $("kr-tg-status");
    const tg = KR.status?.telegram || {};
    let txt = "Telegram --";
    let cls = "mono dim";
    if (tg.configured) {
      txt = `Telegram ${tg.enabled ? "ON" : "OFF"}${tg.chat_id_masked ? " · " + tg.chat_id_masked : ""}`;
      cls = `mono ${tg.enabled ? "emerald" : "dim"}`;
    } else if (KR.status) {
      txt = lang === "zh" ? "Telegram 未配置" : "Telegram not set";
    }
    if (lastTg && lastTg.attempted) {
      txt += lastTg.sent ? " · ✓ sent" : ` · ✕ ${lastTg.error || lastTg.skipped_reason || "fail"}`;
    } else if (tg.last_error) {
      txt += " · ✕";
      el.title = String(tg.last_error);
    }
    el.textContent = txt;
    el.className = cls;
  }

  function renderKronosBacktest(bt) {
    KR.backtest = bt || null;
    const body = $("kr-bt-body");
    const vp = $("kr-bt-verdict");
    const has = Boolean(bt && bt.has_data !== false && (bt.kronos || bt.random_baseline));
    if (!has) {
      body.innerHTML = `<tr><td colspan="4" class="dim">${T("kr_bt_empty")}</td></tr>`;
      vp.textContent = "--";
      vp.className = "ai-pill mono";
      $("kr-bt-meta").textContent = "EQUITY · KRONOS vs RANDOM";
      const c = setupHiDPI($("kr-bt-canvas"));
      if (c) c.ctx.clearRect(0, 0, c.w, c.h);
      return;
    }
    const k = bt.kronos || {};
    const r = bt.random_baseline || {};
    const a = bt.alpha || bt.alpha_vs_random || {};
    const v = bt.verdict || "--";
    vp.textContent = fin(a.z_score) ? `${v} · z ${num(a.z_score).toFixed(2)}` : v;
    vp.className = `ai-pill mono ${v === "EDGE_CONFIRMED" ? "bull" : v === "NO_EDGE" ? "bear" : v === "MARGINAL" ? "warn" : ""}`;
    const M = T("kr_metrics");
    const rows = [
      [M.wr, k.win_rate_pct, r.win_rate_pct, a.win_rate_diff_pct, (x) => `${x.toFixed(1)}%`, true],
      [M.pf, k.profit_factor, r.profit_factor, a.profit_factor_diff ?? a.pf_diff, (x) => x.toFixed(2), true],
      [M.ret, k.total_return_pct, r.total_return_pct, a.return_diff_pct, (x) => `${x >= 0 ? "+" : ""}${x.toFixed(2)}%`, true],
      [M.dd, k.max_drawdown_pct, r.max_drawdown_pct, null, (x) => `${Math.abs(x).toFixed(2)}%`, false],
      [M.sharpe, k.sharpe, r.sharpe, a.sharpe_diff, (x) => x.toFixed(2), true],
      [M.avgr, k.avg_r ?? k.expectancy_r, r.avg_r ?? r.expectancy_r, a.expectancy_diff_r, (x) => `${x >= 0 ? "+" : ""}${x.toFixed(3)}R`, true],
      [M.trades, k.trade_count, r.trade_count, null, (x) => String(Math.round(x)), null],
    ];
    body.innerHTML = rows
      .map(([lbl, kv, rv, dv, fmt, higher]) => {
        const kn = num(kv);
        const rn = num(rv);
        let d = num(dv);
        if (!Number.isFinite(d) && Number.isFinite(kn) && Number.isFinite(rn)) d = higher === false ? Math.abs(kn) - Math.abs(rn) : kn - rn;
        const good = higher === null || !Number.isFinite(d) ? null : higher ? d > 0 : d < 0;
        const dTxt = higher === null || !Number.isFinite(d) ? "--" : `${d >= 0 ? "+" : ""}${d.toFixed(Math.abs(d) < 1 ? 3 : 2)}`;
        return `<tr>
          <td>${esc(lbl)}</td>
          <td class="cyan">${Number.isFinite(kn) ? fmt(kn) : "--"}</td>
          <td class="dim">${Number.isFinite(rn) ? fmt(rn) : "--"}</td>
          <td class="${good === null ? "dim" : good ? "emerald" : "coral"}">${dTxt}</td>
        </tr>`;
      })
      .join("");
    const metaBits = [bt.timeframe, fin(bt.bars_used) ? `${bt.bars_used} bars` : "", fin(bt.window_count ?? bt.n_windows) && fin(bt.n_samples) ? `${bt.window_count ?? bt.n_windows}×${bt.n_samples}` : ""].filter(Boolean);
    $("kr-bt-meta").textContent = `EQUITY · ${metaBits.join(" · ")}`;
    $("kr-bt-meta").title = `${bt.symbol || ""} ${bt.timeframe || ""} · ${bt.bars_used ?? "--"} bars · ${bt.window_count ?? bt.n_windows ?? "--"} windows · ${bt.n_samples ?? "--"} paths${fin(a.z_score) ? ` · z ${num(a.z_score).toFixed(2)}` : ""}`;

    // Equity comparison canvas
    let kEq = [];
    let rEq = [];
    if (Array.isArray(bt.equity_curve) && bt.equity_curve.length) {
      kEq = bt.equity_curve.map((p) => num(p.kronos_equity ?? p.kronos));
      rEq = bt.equity_curve.map((p) => num(p.random_equity ?? p.random));
    } else {
      kEq = (k.equity_curve || []).map((p) => num(typeof p === "object" ? p.equity ?? p.value : p));
      rEq = (r.equity_curve || []).map((p) => num(typeof p === "object" ? p.equity ?? p.value : p));
    }
    const c = setupHiDPI($("kr-bt-canvas"));
    if (!c) return;
    const { ctx, w, h } = c;
    ctx.clearRect(0, 0, w, h);
    const all = [...kEq, ...rEq].filter(Number.isFinite);
    if (all.length < 2) return;
    const mn = Math.min(...all);
    const mx = Math.max(...all);
    const span = Math.max(mx - mn, 1e-9);
    const mapY = (val) => h - 6 - ((val - mn) / span) * (h - 28);
    const draw = (arr, color, lw, dash) => {
      const pts = arr.filter(Number.isFinite);
      if (pts.length < 2) return;
      ctx.beginPath();
      pts.forEach((val, i) => {
        const x = (i / (pts.length - 1)) * (w - 4) + 2;
        if (i === 0) ctx.moveTo(x, mapY(val));
        else ctx.lineTo(x, mapY(val));
      });
      ctx.setLineDash(dash || []);
      ctx.strokeStyle = color;
      ctx.lineWidth = lw;
      ctx.stroke();
      ctx.setLineDash([]);
    };
    const base = kEq.find(Number.isFinite) ?? rEq.find(Number.isFinite);
    if (Number.isFinite(base) && base > mn && base < mx) {
      ctx.strokeStyle = "rgba(255,255,255,0.1)";
      ctx.setLineDash([2, 3]);
      ctx.beginPath();
      ctx.moveTo(0, mapY(base));
      ctx.lineTo(w, mapY(base));
      ctx.stroke();
      ctx.setLineDash([]);
    }
    draw(rEq, "rgba(148, 163, 184, 0.75)", 1.3, [4, 3]);
    draw(kEq, PAL.accent, 2);
    ctx.font = "600 9px 'JetBrains Mono', monospace";
    ctx.textAlign = "left";
    ctx.fillStyle = PAL.accent;
    ctx.fillText("KRONOS", 6, 11);
    ctx.fillStyle = "rgba(148, 163, 184, 0.9)";
    ctx.fillText(lang === "zh" ? "随机基准" : "RANDOM", 58, 11);
  }

  function renderKronosStatus() {
    const st = KR.status || {};
    const m = st.model || {};
    const pill = $("kr-model-pill");
    const state = String(m.state || m.status || (m.ready ? "ready" : "not_loaded")).toUpperCase();
    if (m.ready) {
      pill.textContent = `READY · ${String(m.device || "").toUpperCase() || "CPU"}`;
      pill.className = "ai-pill mono bull";
    } else if (m.loading || ["DOWNLOADING", "LOADING"].includes(state)) {
      pill.textContent = `${state} ${fin(m.progress_pct) ? Math.round(num(m.progress_pct)) + "%" : ""}`.trim();
      pill.className = "ai-pill mono warn";
    } else if (state === "ERROR" || m.error) {
      pill.textContent = "MODEL ERROR";
      pill.className = "ai-pill mono bear";
    } else {
      pill.textContent = lang === "zh" ? "模型未加载" : "NOT LOADED";
      pill.className = "ai-pill mono";
    }
    pill.title = [m.model_id, m.tokenizer_id, m.message, m.error].filter(Boolean).join(" · ");

    const pj = st.predict_job || {};
    const bj = st.backtest_job || {};
    if (!KR.busyPredict && !KR.busyBacktest) {
      $("kr-run-state").textContent = pj.running
        ? `${T("kr_btn_predicting")}…`
        : bj.running
        ? `${T("kr_btn_backtesting")}…`
        : "";
    }
    const running = Boolean(pj.running || bj.running);
    if (KR.prevJobRunning && !running) {
      loadKronosLatest(true);
      loadKronosBacktestLatest();
    }
    KR.prevJobRunning = running;
    renderKronosTelegram(null);
    if (!(KR.latest && KR.latest.jev) && !(KR.jev && KR.jev.key === krKey())) renderKronosJev(null);
    if (KR.latest) {
      const src = $("kr-gm-source");
      if (src.textContent === "--" && st.gemini?.configured) src.textContent = "GEMINI READY";
    }
    renderKronosConfigStatus();
    const ap = st.auto_predict;
    if (ap && Number.isFinite(Number(ap.run_count))) {
      if (KR.lastRunCount !== undefined && Number(ap.run_count) !== KR.lastRunCount && !KR.busyPredict) loadKronosLatest(false);
      KR.lastRunCount = Number(ap.run_count);
    }
    renderKronosLive();
  }

  function renderKronosConfigStatus() {
    const el = $("kr-cfg-status");
    if (!el) return;
    const st = KR.status;
    if (!st) {
      el.textContent = T("kr_offline");
      return;
    }
    const g = st.gemini || {};
    const tg = st.telegram || {};
    const yes = lang === "zh" ? "已配置" : "configured";
    const no = lang === "zh" ? "未配置" : "not set";
    el.innerHTML = `
      Gemini: <strong class="${g.configured ? "emerald" : "amber"}">${g.configured ? yes : no}</strong>
      ${g.key_masked ? ` · ${esc(g.key_masked)}` : ""} · ${esc(g.model || "--")}${g.sdk_available === false ? " · SDK missing" : ""}<br>
      Telegram: <strong class="${tg.configured ? "emerald" : "amber"}">${tg.configured ? yes : no}</strong>
      ${tg.bot_token_masked ? ` · ${esc(tg.bot_token_masked)}` : ""}${tg.chat_id_masked ? ` · chat ${esc(tg.chat_id_masked)}` : ""} · ${tg.enabled ? "ON" : "OFF"}${fin(tg.cooldown_seconds) ? ` · cooldown ${tg.cooldown_seconds}s` : ""}${
      st.jev
        ? `<br>JEV: <strong class="${st.jev.configured ? "emerald" : "amber"}">${st.jev.configured ? yes : no}</strong>${st.jev.key_masked ? ` · ${esc(st.jev.key_masked)}` : ""} · ${esc(st.jev.model || "--")} · veto→S2 ${st.jev.veto_skips_gemini ? "ON" : "OFF"}`
        : ""
    }`;
  }

  async function loadKronosStatus() {
    try {
      const r = await fetch("/api/kronos/status");
      if (!r.ok) throw new Error(String(r.status));
      KR.status = await r.json();
      const wasOffline = KR.backendOk === false;
      KR.backendOk = true;
      if (!KR.autoSynced && KR.status.auto_predict) {
        KR.autoSynced = true;
        const ap = KR.status.auto_predict;
        if (localStorage.getItem("grok_kr_tf") || localStorage.getItem("grok_kr_h")) {
          krSyncAuto();
        } else {
          // No saved preference: follow the backend live loop's timeframe / horizon
          if (["M5", "M15", "H1"].includes(ap.timeframe)) KR.tf = ap.timeframe;
          if ([24, 50, 100].includes(Number(ap.pred_len))) KR.h = Number(ap.pred_len);
          document.querySelectorAll("#kr-tf-pills .prec-pill").forEach((x) => x.classList.toggle("active", x.getAttribute("data-krtf") === KR.tf));
          document.querySelectorAll("#kr-h-pills .prec-pill").forEach((x) => x.classList.toggle("active", Number(x.getAttribute("data-krh")) === KR.h));
          KR.loadedKey = "";
        }
      }
      renderKronosStatus();
      if (wasOffline || !KR.loadedKey) krMaybeReload(true);
    } catch (_) {
      KR.backendOk = false;
      const pill = $("kr-model-pill");
      pill.textContent = T("kr_offline");
      pill.className = "ai-pill mono warn";
      renderKronosConfigStatus();
    }
  }

  async function loadKronosLatest(force = false) {
    const sym = krSymbol();
    const tf = KR.tf;
    try {
      const r = await fetch(`/api/kronos/latest?symbol=${encodeURIComponent(sym)}&timeframe=${encodeURIComponent(tf)}`);
      if (!r.ok) return;
      const d = await r.json();
      if (sym !== krSymbol() || tf !== KR.tf) return;
      if (!force && KR.latest && d.prediction_id && d.prediction_id === KR.latest.prediction_id) return;
      const isNew = Boolean(KR.latest && d.prediction_id && d.prediction_id !== KR.latest.prediction_id);
      renderKronosPanel({ symbol: sym, timeframe: tf, ...d });
      if (isNew && !force) krFlash();
    } catch (_) {}
  }

  async function loadKronosBacktestLatest() {
    const sym = krSymbol();
    const tf = KR.tf;
    try {
      const r = await fetch(`/api/kronos/backtest/latest?symbol=${encodeURIComponent(sym)}&timeframe=${encodeURIComponent(tf)}`);
      if (!r.ok) return;
      const d = await r.json();
      if (sym !== krSymbol() || tf !== KR.tf) return;
      renderKronosBacktest(d);
    } catch (_) {}
  }

  function krMaybeReload(force = false) {
    if (KR.backendOk !== true) return;
    const key = krKey();
    if (!force && key === KR.loadedKey) return;
    KR.loadedKey = key;
    loadKronosLatest(true);
    loadKronosBacktestLatest();
  }

  async function runKronosPredict() {
    if (KR.busyPredict) return;
    KR.busyPredict = true;
    const sym = krSymbol();
    const tf = KR.tf;
    const btn = $("kr-btn-predict");
    const t0 = Date.now();
    const tick = () => { $("kr-run-state").textContent = `${T("kr_btn_predicting")} · ${sym} ${tf} · ${Math.round((Date.now() - t0) / 1000)}s`; };
    tick();
    const timer = setInterval(tick, 500);
    btn.disabled = true;
    playHudChime(720, 0.07);
    try {
      const r = await fetch("/api/kronos/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ symbol: sym, timeframe: tf, n_samples: 100, pred_len: KR.h, run_gemini: true, notify_telegram: Boolean(KR.status?.telegram?.enabled) }),
      });
      const d = await r.json().catch(() => ({}));
      if (!r.ok || d.ok === false) {
        showToast(`Kronos: ${krErr(d, r.status)}`, "err");
      } else {
        KR.loadedKey = `${sym}|${tf}`;
        renderKronosPanel({ symbol: sym, timeframe: tf, ...d });
        const dec = d.gemini?.decision || d.signal?.decision || d.signal?.quant_decision || "--";
        showToast(`Kronos ${sym} ${tf} → ${d.forecast?.consensus || ""} · ${dec}`, dec === "EXECUTE" ? "info" : "warn");
      }
    } catch (e) {
      showToast(`Kronos: ${e.message || "network error"}`, "err");
    } finally {
      clearInterval(timer);
      KR.busyPredict = false;
      btn.disabled = false;
      $("kr-run-state").textContent = "";
      loadKronosStatus();
    }
  }

  async function runKronosBacktest() {
    if (KR.busyBacktest) return;
    KR.busyBacktest = true;
    const sym = krSymbol();
    const tf = KR.tf;
    const btn = $("kr-btn-backtest");
    const t0 = Date.now();
    const tick = () => { $("kr-run-state").textContent = `${T("kr_btn_backtesting")} · ${sym} ${tf} · ${Math.round((Date.now() - t0) / 1000)}s`; };
    tick();
    const timer = setInterval(tick, 500);
    btn.disabled = true;
    try {
      const r = await fetch("/api/kronos/backtest", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ symbol: sym, timeframe: tf, bars: 1500, n_windows: 24, n_samples: 40 }),
      });
      const d = await r.json().catch(() => ({}));
      if (!r.ok || d.ok === false) showToast(`Backtest: ${krErr(d, r.status)}`, "err");
      else {
        renderKronosBacktest(d);
        showToast(`Kronos vs Random · ${sym} ${tf} → ${d.verdict || "--"}`, d.verdict === "EDGE_CONFIRMED" ? "info" : "warn");
      }
    } catch (e) {
      showToast(`Backtest: ${e.message || "network error"}`, "err");
    } finally {
      clearInterval(timer);
      KR.busyBacktest = false;
      btn.disabled = false;
      $("kr-run-state").textContent = "";
      loadKronosStatus();
    }
  }

  async function runKronosSetup() {
    try {
      const r = await fetch("/api/kronos/setup", { method: "POST" });
      const d = await r.json().catch(() => ({}));
      showToast(r.ok ? (lang === "zh" ? "Kronos-small 正在后台下载 / 预热..." : "Kronos-small downloading / warming up...") : `Setup: ${krErr(d, r.status)}`, r.ok ? "info" : "err");
    } catch (e) {
      showToast(`Setup: ${e.message}`, "err");
    }
    loadKronosStatus();
  }

  async function testKronosTelegram() {
    const msgEl = $("kr-cfg-msg");
    try {
      const r = await fetch("/api/kronos/telegram/test", { method: "POST" });
      const d = await r.json().catch(() => ({}));
      const ok = r.ok && d.ok;
      const txt = ok ? `Telegram ✓ message_id ${d.message_id ?? "--"}` : `Telegram ✕ ${krErr(d, d.status_code || r.status)}`;
      showToast(txt, ok ? "info" : "err");
      if (msgEl) msgEl.textContent = txt;
    } catch (e) {
      showToast(`Telegram ✕ ${e.message}`, "err");
    }
    loadKronosStatus();
  }

  function openKronosConfig() {
    ["kr-cfg-gkey", "kr-cfg-tgtoken", "kr-cfg-tgchat"].forEach((id) => { $(id).value = ""; });
    const g = KR.status?.gemini || {};
    const tg = KR.status?.telegram || {};
    $("kr-cfg-gkey").placeholder = g.key_masked || "••••";
    $("kr-cfg-tgtoken").placeholder = tg.bot_token_masked || "••••";
    $("kr-cfg-tgchat").placeholder = tg.chat_id_masked || "••••";
    const models = Array.isArray(g.available_models) && g.available_models.length ? g.available_models : ["gemini-2.5-flash", "gemini-2.5-pro"];
    const sel = $("kr-cfg-gmodel");
    sel.innerHTML = models.map((mm) => `<option value="${esc(mm)}">${esc(mm)}</option>`).join("");
    if (g.model && models.includes(g.model)) sel.value = g.model;
    $("kr-cfg-tgenabled").checked = Boolean(tg.enabled);
    const jv = KR.status?.jev || {};
    $("kr-cfg-jevkey").value = "";
    $("kr-cfg-jevkey").placeholder = jv.key_masked || "••••";
    $("kr-cfg-jevmodel").value = "";
    $("kr-cfg-jevmodel").placeholder = jv.model || "jev-latest";
    $("kr-cfg-jevurl").value = "";
    $("kr-cfg-jevurl").placeholder = jv.base_url || "https://api.typesafe.ai";
    $("kr-cfg-jevveto").checked = jv.veto_skips_gemini !== undefined ? Boolean(jv.veto_skips_gemini) : true;
    $("kr-cfg-msg").textContent = "";
    renderKronosConfigStatus();
    $("modal-kronos").classList.remove("hidden");
  }

  async function saveKronosConfig() {
    const body = { gemini_model: $("kr-cfg-gmodel").value, telegram_enabled: $("kr-cfg-tgenabled").checked };
    const gk = $("kr-cfg-gkey").value.trim();
    const tt = $("kr-cfg-tgtoken").value.trim();
    const tc = $("kr-cfg-tgchat").value.trim();
    if (gk) body.gemini_api_key = gk;
    if (tt) body.telegram_bot_token = tt;
    if (tc) body.telegram_chat_id = tc;
    const jk = $("kr-cfg-jevkey").value.trim();
    const jm = $("kr-cfg-jevmodel").value.trim();
    const ju = $("kr-cfg-jevurl").value.trim();
    if (jk) body.jev_api_key = jk;
    if (jm) body.jev_model = jm;
    if (ju) body.jev_base_url = ju;
    body.jev_veto_skips_gemini = $("kr-cfg-jevveto").checked;
    const msgEl = $("kr-cfg-msg");
    try {
      const r = await fetch("/api/kronos/config", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const d = await r.json().catch(() => ({}));
      ["kr-cfg-gkey", "kr-cfg-tgtoken", "kr-cfg-tgchat", "kr-cfg-jevkey", "kr-cfg-jevmodel", "kr-cfg-jevurl"].forEach((id) => { $(id).value = ""; });
      msgEl.textContent = r.ok && d.ok !== false ? (lang === "zh" ? "✓ 已保存" : "✓ Saved") : `✕ ${krErr(d, r.status)}`;
    } catch (e) {
      msgEl.textContent = `✕ ${e.message}`;
    }
    await loadKronosStatus();
  }

  function bindKronosControls() {
    document.querySelectorAll("#kr-h-pills .prec-pill").forEach((b) => {
      b.classList.toggle("active", Number(b.getAttribute("data-krh")) === KR.h);
      b.addEventListener("click", () => {
        KR.h = Number(b.getAttribute("data-krh"));
        localStorage.setItem("grok_kr_h", String(KR.h));
        document.querySelectorAll("#kr-h-pills .prec-pill").forEach((x) => x.classList.toggle("active", x === b));
        if (!KR.latest || KR.latest.has_data === false) renderKronosPanel({ symbol: krSymbol(), timeframe: KR.tf, has_data: false });
        const live = Boolean(KR.status?.auto_predict?.enabled);
        showToast(
          lang === "zh"
            ? `预测长度已设为 ${KR.h} 根 · ${live ? "LIVE 自动预测即将刷新" : "点击「运行预测」生效"}`
            : `Horizon set to ${KR.h} bars · ${live ? "live auto-predict refreshing" : "click Run Forecast"}`,
          "info"
        );
        krSyncAuto();
      });
    });
    document.querySelectorAll("#kr-tf-pills .prec-pill").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-krtf") === KR.tf);
      b.addEventListener("click", () => {
        KR.tf = b.getAttribute("data-krtf");
        localStorage.setItem("grok_kr_tf", KR.tf);
        document.querySelectorAll("#kr-tf-pills .prec-pill").forEach((x) => x.classList.toggle("active", x === b));
        renderKronosPanel({ symbol: krSymbol(), timeframe: KR.tf, has_data: false });
        renderKronosBacktest(null);
        krMaybeReload(true);
        krSyncAuto();
      });
    });
    $("kr-btn-predict").addEventListener("click", runKronosPredict);
    $("kr-btn-backtest").addEventListener("click", runKronosBacktest);
    $("kr-btn-setup").addEventListener("click", runKronosSetup);
    $("kr-btn-config").addEventListener("click", openKronosConfig);
    $("kr-btn-tg-test").addEventListener("click", testKronosTelegram);
    $("kr-cfg-test").addEventListener("click", testKronosTelegram);
    $("kr-cfg-save").addEventListener("click", saveKronosConfig);
    $("kr-btn-jev").addEventListener("click", runKronosJev);
    $("kr-live-pill").addEventListener("click", toggleKronosAuto);
    $("kr-btn-latest").addEventListener("click", krSetLatestView);
    $("tv-btn-latest").addEventListener("click", mainSetLatestView);
    $("kr-cfg-jevtest").addEventListener("click", testKronosJev);
  }

  // ===== WEBSOCKET =====
  function connectWS() {
    const proto = location.protocol === "https:" ? "wss" : "ws";
    const ws = new WebSocket(`${proto}://${location.host}/ws/live`);
    ws.onmessage = (ev) => {
      try {
        const msg = JSON.parse(ev.data);
        if (msg && msg.type === "kronos_update") {
          krOnLiveUpdate(msg.kronos_live, msg.data);
          return;
        }
        applyState(msg);
      } catch (e) {
        console.error("WS parse error", e);
      }
    };
    ws.onclose = () => setTimeout(connectWS, 2000);
    ws.onerror = () => ws.close();
  }

  window.__closeMt5 = async (ticket) => {
    await fetch(`/api/trade/close-mt5/${encodeURIComponent(ticket)}`, { method: "POST" });
    refreshCandles(focusSymbol, periodOverride);
  };

  function bindControls() {
    document.querySelectorAll("[data-close]").forEach((btn) => {
      btn.addEventListener("click", () => $(btn.getAttribute("data-close")).classList.add("hidden"));
    });

    document.querySelectorAll(".modal").forEach((modal) => {
      modal.addEventListener("click", (e) => {
        if (e.target === modal) modal.classList.add("hidden");
      });
    });

    window.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        document.querySelectorAll(".modal").forEach((m) => m.classList.add("hidden"));
      }
    });

    $("btn-sfx-toggle").addEventListener("click", () => {
      sfxEnabled = !sfxEnabled;
      $("btn-sfx-toggle").textContent = sfxEnabled ? "🔊" : "🔇";
      playHudChime(780, 0.08);
    });

    document.querySelectorAll("#profile-pills .prof-pill[data-prof]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        playHudChime(620, 0.07);
        await fetch("/api/control/profile", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ profile: btn.getAttribute("data-prof") }),
        });
      });
    });

    $("btn-news-shield").addEventListener("click", async () => {
      const next = !(latestState?.news_shield?.enabled ?? true);
      playHudChime(next ? 820 : 420, 0.08);
      await fetch("/api/control/news-shield", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ enabled: next }),
      });
    });

    $("btn-lang-toggle").addEventListener("click", () => {
      playHudChime(700, 0.06);
      lang = lang === "zh" ? "en" : "zh";
      localStorage.setItem("grok_lang", lang);
      applyLanguage();
      refreshCandles(focusSymbol, periodOverride);
    });

    $("btn-pairs").addEventListener("click", openPairsModal);
    $("btn-pairs-inline").addEventListener("click", openPairsModal);
    $("pairs-search-input").addEventListener("input", renderPairsModal);

    $("btn-pairs-check-all").addEventListener("click", () => {
      if (!symbolsCatalogCache) return;
      (symbolsCatalogCache.open_charts || []).forEach((c) => modalSelectedSet.add(c.symbol));
      renderPairsModal();
    });

    $("btn-pairs-clear").addEventListener("click", () => {
      modalSelectedSet.clear();
      renderPairsModal();
    });

    $("btn-sync-all-open").addEventListener("click", async () => {
      await fetch("/api/symbols/sync-open-charts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ period_filter: "ALL" }),
      });
      $("modal-pairs").classList.add("hidden");
      refreshCandles(focusSymbol, periodOverride);
    });

    $("btn-sync-m5-open").addEventListener("click", async () => {
      await fetch("/api/symbols/sync-open-charts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ period_filter: "M5" }),
      });
      $("modal-pairs").classList.add("hidden");
      refreshCandles(focusSymbol, periodOverride);
    });

    $("btn-sync-h1-open").addEventListener("click", async () => {
      await fetch("/api/symbols/sync-open-charts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ period_filter: "H1" }),
      });
      $("modal-pairs").classList.add("hidden");
      refreshCandles(focusSymbol, periodOverride);
    });

    $("btn-apply-pairs").addEventListener("click", async () => {
      const syms = Array.from(modalSelectedSet);
      if (!syms.length) return;
      const btn = $("btn-apply-pairs");
      btn.textContent = T("btn_applying");
      try {
        const resp = await fetch("/api/symbols/select", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            symbols: syms,
            focus_symbol: syms.includes(focusSymbol) ? focusSymbol : syms[0],
            run_backtest: true,
          }),
        });
        if (resp.ok) {
          const d = await resp.json();
          focusSymbol = d.focus_symbol;
          $("modal-pairs").classList.add("hidden");
          await refreshCandles(focusSymbol, periodOverride);
        }
      } finally {
        btn.textContent = T("btn_apply_pairs");
      }
    });

    document.querySelectorAll("#precision-pills .prec-pill").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const p = btn.getAttribute("data-prec");
        periodOverride = p;
        document.querySelectorAll("#precision-pills .prec-pill").forEach((b) => {
          b.classList.toggle("active", b.getAttribute("data-prec") === p);
        });
        await fetch("/api/precision", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ precision: p }),
        });
        lastCandleFetch = Date.now();
        await refreshCandles(focusSymbol, periodOverride);
      });
    });

    $("btn-alpha-lab").addEventListener("click", () => openAlphaLabModal());
    $("btn-run-alpha-explore").addEventListener("click", runAlphaExploration);
    $("btn-alpha-auto").addEventListener("click", () => window.__pinAlpha("AUTO"));
    document.querySelectorAll("#alpha-lab-prec-pills .prec-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        alphaLabPeriod = btn.getAttribute("data-aprec");
        document.querySelectorAll("#alpha-lab-prec-pills .prec-pill").forEach((b) => {
          b.classList.toggle("active", b.getAttribute("data-aprec") === alphaLabPeriod);
        });
        runAlphaExploration();
      });
    });

    $("btn-pipeline").addEventListener("click", openPipelineModal);

    $("btn-quantstats").addEventListener("click", () => {
      $("quantstats-iframe").src = `/api/quantstats/report?t=${Date.now()}`;
      $("modal-quantstats").classList.remove("hidden");
    });

    $("btn-backtest").addEventListener("click", async () => {
      const btn = $("btn-backtest");
      btn.textContent = T("btn_backtest_run");
      try {
        await fetch("/api/backtest/run", { method: "POST" });
      } finally {
        btn.textContent = T("btn_backtest");
      }
    });

    $("btn-mode-toggle").addEventListener("click", async () => {
      const isLive = latestState?.header?.mode === "live";
      if (isLive) {
        await fetch("/api/control/mode", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ mode: "monitor", confirm_live: false }),
        });
      } else {
        $("modal-live-confirm").classList.remove("hidden");
      }
    });

    $("btn-confirm-live-go").addEventListener("click", async () => {
      await fetch("/api/control/mode", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mode: "live", confirm_live: true }),
      });
      $("modal-live-confirm").classList.add("hidden");
    });

    const aiRef = $("btn-ai-refresh");
    if (aiRef) {
      aiRef.addEventListener("click", () => loadAiAnalysis(focusSymbol, true));
    }

    $("btn-kill").addEventListener("click", async () => {
      const next = !latestState?.header?.kill_switch;
      await fetch("/api/control/kill-switch", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ enabled: next, close_all_mt5: false }),
      });
    });
  }

  window.addEventListener("DOMContentLoaded", async () => {
    initLightweightChart();
    initKronosChart();
    bindControls();
    bindIctControls();
    bindKronosControls();
    applyLanguage();
    animateAmbientBackground();
    animateTorus();
    try {
      const r = await fetch("/api/state");
      if (r.ok) {
        const st = await r.json();
        focusSymbol = st.header?.focus_symbol || "";
        applyState(st);
      }
    } catch (e) {
      console.error("Initial state load failed", e);
    }
    if (focusSymbol) {
      await refreshCandles(focusSymbol, periodOverride);
      await loadAiAnalysis(focusSymbol, false);
    }
    connectWS();
    loadKronosStatus();
    setInterval(loadKronosStatus, 12000);
    setInterval(krTickAge, 1000);
  });
})();
