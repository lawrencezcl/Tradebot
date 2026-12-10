(() => {
  "use strict";

  const I18N = {
    zh: {
      nav_terminal: "交易终端",
      nav_ai: "AI 分析",
      nav_blocks: "策略节点",
      nav_arena: "策略排行",
      nav_matrix: "深度矩阵",
      btn_open_ai_full: "完整 AI 深度报告 →",
      ai_title: "AI 智能量化分析与持仓诊断",
      ai_sub: "短线 (M5) 与中线 (H1) 多周期技术形态识别、指标矩阵、多空概率、双周期交易计划与现有实盘持仓风控建议",
      btn_ai_refresh: "刷新深度分析",
      ai_patterns_title: "各大技术形态与结构识别 (M5 / H1)",
      ai_ind_title: "全维度技术指标矩阵 (短线 M5 vs 中线 H1)",
      ai_pos_title: "现有实盘持仓深度诊断与操盘建议",
      ai_pos_sub: "逐笔核查止损完备性、单 ATR 净值敞口、短中线趋势背离，并提供建议保护止损/止盈与一键应用",
      hdr_equity: "实盘净值",
      hdr_pnl: "浮动盈亏",
      hdr_streak: "连胜乘数",
      hdr_session: "当前时段",
      btn_pairs: (n) => `品种 (${n})`,
      btn_quantstats: "绩效",
      btn_pipeline: "诊断",
      btn_kill: "急停",
      btn_kill_on: "已急停",
      btn_monitor: "只读监控",
      btn_live: "实盘自动",
      btn_lang: "EN",
      wl_title: "MT5 监控品种",
      wl_manage: "管理",
      wl_search_ph: "过滤品种...",
      col_pair: "品种 / 周期",
      col_price: "价格 / 评分",
      lbl_poc: "筹码峰",
      btn_alpha_lab: "指标实验室",
      btn_backtest: "重新回测",
      btn_backtest_run: "回测中...",
      dock_pos: "实盘持仓",
      dock_ai: "AI 决策逻辑",
      dock_logs: "系统执行日志",
      dock_deals: "MT5 历史成交",
      ticket_title: "实盘策略计划",
      lv_sl: "止损 SL",
      lv_tp1: "止盈1 · 保本",
      lv_tp2: "止盈2 · 追踪",
      tm_lot: "1/4 凯利建议手数",
      tm_rr: "风险回报比",
      tm_oos: "样本外胜率 / PF",
      tm_alpha: "激活策略",
      btn_exec_sniper: "风控执行",
      panel_compound: "小账户复利引擎",
      prof_monk: "稳健 1%",
      prof_sniper: "狙击 1.5%",
      prof_turbo: "加速 2%",
      ckpi_risk: "单笔风险上限",
      ckpi_floor: "利润保护底线",
      ckpi_proj: "30笔复利预估",
      sub_mt5_free: "可用保证金",
      sub_mt5_bal: "账户余额",
      sub_mt5_hist: "历史已实现",
      btn_shield_on: "新闻护盾: 开",
      btn_shield_off: "新闻护盾: 关",
      blocks_title: "可视化量化决策流水线 · Trading Block Studio",
      blocks_sub: "点击节点开关可实时启停多周期共振、新闻波动盾与反马丁复利模块",
      sniper_title: "主力三品种实盘狙击雷达 (XAUUSDz / USTECz / BTCUSDz)",
      arena_title: "策略竞技场 · Alpha Arena",
      arena_sub: "6 大量化策略家族在全部 MT5 实盘品种上的实时 Walk-Forward (60% IS / 40% OOS) 对比",
      arena_tuned_title: "Walk-Forward 专项调优参数包 (XAUUSDz / USTECz / BTCUSDz)",
      btn_alpha_auto: "自动优选冠军",
      btn_run_explore: "运行实证探索",
      btn_exploring: "探索中...",
      btn_pin: "采用",
      panel_wallet: "账户净值与 6×6 胜负矩阵",
      panel_entanglement: "品种相关性矩阵",
      panel_microfish: "六路群体智能体共识",
      panel_river: "500ms 逐笔流动性深度",
      panel_edge: "统计优势振荡器",
      panel_mc: "蒙特卡洛退出模拟 (100 路径)",
      panel_scoremix: "最近 90 次评分分布",
      panel_tape: "实时逐笔成交流",
      edge_model_p: "模型概率",
      edge_veloc: "动量速率",
      regime_trend: "趋势态",
      regime_range: "震荡态",
      empty_pos: "当前无 MT5 实盘持仓 · 系统实时监控 17 个图表信号",
      empty_deals: "暂无历史平仓成交记录",
      btn_close: "平仓",
      guard_on: "风控护卫运行中",
      guard_kill: "急停已激活",
      algo_on: "算法开",
      algo_off: "算法锁",
      modal_pairs_title: "选择 MT5 交易对",
      btn_sync_all: "同步全部 MT5 图表",
      btn_sync_m5: "仅 M5",
      btn_sync_h1: "仅 H1",
      btn_check_all: "全选",
      btn_clear_sel: "清空",
      btn_cancel: "取消",
      btn_apply_pairs: "应用所选交易对",
      modal_alpha_title: "高胜率指标实验室 (5s / 15s / 30s / M1 / M5 / H1)",
      modal_pipe_title: "10 模块闭环诊断与 MT5 MCP 状态",
      modal_qs_title: "QuantStats 自动化绩效报告",
      btn_open_tab: "新标签打开",
      modal_live_title: "确认开启 MT5 实盘自动执行？",
      modal_live_warn: "当前连接的 MT5 账户为真实资金账户（请核对顶栏服务器与净值）。",
      modal_live_sub: "所有订单均受独立确定性风控护卫限制（评分、优势、点差、3× 成本比、1/4 凯利仓位、单笔风险上限、冷却时间、日最大回撤 3% 急停，并遵守 MT5 工具栏算法交易开关权限）。",
      btn_stay_monitor: "保持只读监控",
      btn_confirm_live: "确认开启实盘自动",
      tag_map: { TRADE: "成交", VETO: "拦截", HOLD: "观望", SCAN: "扫描", VBT: "回测", MCP: "MT5" },
    },
    en: {
      nav_terminal: "Terminal",
      nav_ai: "AI Analyst",
      nav_blocks: "Blocks",
      nav_arena: "Arena",
      nav_matrix: "Matrix",
      btn_open_ai_full: "Full AI Report →",
      ai_title: "AI Quant Analyst & Position Advisor",
      ai_sub: "Short-term (M5) & medium-term (H1) chart patterns, indicator matrix, bull/bear probabilities, dual trade plans & live position risk audit",
      btn_ai_refresh: "Refresh Analysis",
      ai_patterns_title: "Detected Chart Patterns & Market Structure (M5 / H1)",
      ai_ind_title: "Technical Indicator Matrix (M5 Short vs H1 Medium)",
      ai_pos_title: "Live MT5 Open Positions Deep Audit & Advice",
      ai_pos_sub: "Checks missing stop-losses, 1-ATR equity risk exposure, MTF trend alignment, and provides one-click suggested SL/TP protection",
      hdr_equity: "Equity",
      hdr_pnl: "Floating PnL",
      hdr_streak: "Streak Mult",
      hdr_session: "Session",
      btn_pairs: (n) => `Pairs (${n})`,
      btn_quantstats: "Report",
      btn_pipeline: "Health",
      btn_kill: "Kill",
      btn_kill_on: "Killed",
      btn_monitor: "Monitor",
      btn_live: "Live Auto",
      btn_lang: "中文",
      wl_title: "MT5 Watchlist",
      wl_manage: "Manage",
      wl_search_ph: "Filter symbol...",
      col_pair: "Symbol / TF",
      col_price: "Price / Score",
      lbl_poc: "ChipPeak",
      btn_alpha_lab: "Alpha Lab",
      btn_backtest: "Backtest",
      btn_backtest_run: "Running...",
      dock_pos: "Open Positions",
      dock_ai: "AI Rationale",
      dock_logs: "Execution Log",
      dock_deals: "MT5 History",
      ticket_title: "Execution Plan",
      lv_sl: "Stop Loss",
      lv_tp1: "TP1 · BE",
      lv_tp2: "TP2 · Trail",
      tm_lot: "1/4 Kelly Size",
      tm_rr: "Risk / Reward",
      tm_oos: "OOS Win Rate / PF",
      tm_alpha: "Active Alpha",
      btn_exec_sniper: "Execute",
      panel_compound: "Compounding Engine",
      prof_monk: "Safe 1%",
      prof_sniper: "Sniper 1.5%",
      prof_turbo: "Turbo 2%",
      ckpi_risk: "Risk / Trade",
      ckpi_floor: "Equity Floor",
      ckpi_proj: "30-Trade Est.",
      sub_mt5_free: "Free Margin",
      sub_mt5_bal: "Balance",
      sub_mt5_hist: "History PnL",
      btn_shield_on: "Shield: ON",
      btn_shield_off: "Shield: OFF",
      blocks_title: "Visual Trading Block Studio",
      blocks_sub: "Toggle MTF Confluence, News Volatility Shield, and Anti-Martingale Streak Compounding live",
      sniper_title: "Core Sniper Radar (XAUUSDz / USTECz / BTCUSDz)",
      arena_title: "Alpha Arena",
      arena_sub: "Live Walk-Forward (60% IS / 40% OOS) comparison across 6 quantitative strategy families",
      arena_tuned_title: "Walk-Forward Tuned Profiles (XAUUSDz / USTECz / BTCUSDz)",
      btn_alpha_auto: "Auto Champion",
      btn_run_explore: "Run Exploration",
      btn_exploring: "Exploring...",
      btn_pin: "Pin",
      panel_wallet: "Equity & 6×6 Outcome Matrix",
      panel_entanglement: "Cross-Asset Correlation",
      panel_microfish: "Six-Agent Swarm Consensus",
      panel_river: "500ms Tick Liquidity River",
      panel_edge: "Edge Oscillator",
      panel_mc: "Monte Carlo Exit (100 Paths)",
      panel_scoremix: "Last 90 Score Distribution",
      panel_tape: "Live Tick Trade Tape",
      edge_model_p: "Model Prob",
      edge_veloc: "Velocity",
      regime_trend: "TREND",
      regime_range: "RANGE",
      empty_pos: "No open MT5 positions · Monitoring live open charts",
      empty_deals: "No closed MT5 deals yet",
      btn_close: "Close",
      guard_on: "Guard Active",
      guard_kill: "Kill Engaged",
      algo_on: "Algo ON",
      algo_off: "Algo Locked",
      modal_pairs_title: "Select MT5 Trading Pairs",
      btn_sync_all: "Sync All MT5 Charts",
      btn_sync_m5: "M5 Only",
      btn_sync_h1: "H1 Only",
      btn_check_all: "Select All",
      btn_clear_sel: "Clear",
      btn_cancel: "Cancel",
      btn_apply_pairs: "Apply Selection",
      modal_alpha_title: "Alpha Lab (5s / 15s / 30s / M1 / M5 / H1)",
      modal_pipe_title: "10-Module Pipeline & MT5 MCP Diagnostics",
      modal_qs_title: "QuantStats Performance Tearsheet",
      btn_open_tab: "Open Tab",
      modal_live_title: "Arm Live MT5 Auto-Execution?",
      modal_live_warn: "The connected MT5 account is a REAL MONEY account (verify server & equity in the top bar).",
      modal_live_sub: "All orders remain gated by the independent deterministic Risk Guard (score, edge, spread, 3x cost ratio, 1/4 Kelly, cooldown, 3% daily DD stop, and MT5 Algo Trading toolbar switch).",
      btn_stay_monitor: "Stay in Monitor",
      btn_confirm_live: "Arm Live MT5",
      tag_map: { TRADE: "FILL", VETO: "VETO", HOLD: "HOLD", SCAN: "SCAN", VBT: "VBT", MCP: "MT5" },
    },
  };

  let lang = localStorage.getItem("grok_lang") || "zh";
  if (lang !== "zh" && lang !== "en") lang = "zh";
  const T = (k) => I18N[lang][k] ?? I18N.en[k] ?? k;
  const $ = (id) => document.getElementById(id);

  let focusSymbol = "";
  let periodOverride = "AUTO";
  let currentView = "terminal";
  let latestState = null;
  let symbolsCatalogCache = null;
  let modalSelectedSet = new Set();
  let alphaLabPeriod = "M5";
  let lastCandleFetch = 0;

  // TradingView Chart state
  let tvChart = null;
  let candleSeries = null;
  let kalmanSeries = null;
  let vwapSeries = null;
  let kamaSeries = null;
  let stPriceLine = null;
  let chipPriceLine = null;
  let torusAngle = 0;

  function fmtUSD(v, sign = false) {
    const n = Number(v || 0);
    const s = sign ? (n >= 0 ? "+" : "-") : (n < 0 ? "-" : "");
    return `${s}$${Math.abs(n).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  }

  function fmtPrice(v, digits = 2) {
    const n = Number(v || 0);
    const d = Math.min(5, Math.max(2, Number(digits || 2)));
    return n.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
  }

  function showToast(msg, kind = "pos") {
    const wrap = $("hud-toast-wrap");
    if (!wrap) return;
    const el = document.createElement("div");
    el.className = `toast ${kind}`;
    el.textContent = msg;
    wrap.appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transition = "opacity 0.25s ease";
      setTimeout(() => el.remove(), 260);
    }, 3000);
  }

  function setupHiDPI(canvas) {
    if (!canvas) return null;
    const rect = canvas.getBoundingClientRect();
    const w = Math.floor(rect.width || canvas.clientWidth || 0);
    const h = Math.floor(rect.height || parseInt(canvas.getAttribute("height") || "0", 10));
    if (w < 10 || h < 10) return null;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
      canvas.width = w * dpr;
      canvas.height = h * dpr;
    }
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx, w, h };
  }

  function applyLanguage() {
    document.documentElement.lang = lang === "zh" ? "zh-CN" : "en";
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const val = T(el.getAttribute("data-i18n"));
      if (typeof val === "string") el.textContent = val;
    });
    $("btn-lang-toggle").textContent = T("btn_lang");
    const wlf = $("wl-filter");
    if (wlf) wlf.placeholder = T("wl_search_ph");
    if (latestState) applyState(latestState);
    if (latestAiData) renderAiAnalysis(latestAiData);
  }

  // ===== HERO TRADINGVIEW LIGHTWEIGHT CHART =====
  function initChart() {
    const container = $("tv-chart");
    if (!container || typeof LightweightCharts === "undefined") return;
    tvChart = LightweightCharts.createChart(container, {
      layout: {
        background: { type: "solid", color: "#06080c" },
        textColor: "#64748b",
        fontFamily: '"JetBrains Mono", monospace',
        fontSize: 10.5,
      },
      grid: {
        vertLines: { color: "rgba(255, 255, 255, 0.035)" },
        horzLines: { color: "rgba(255, 255, 255, 0.035)" },
      },
      crosshair: {
        mode: LightweightCharts.CrosshairMode.Normal,
        vertLine: { color: "rgba(148, 163, 184, 0.35)", labelBackgroundColor: "#171d2c" },
        horzLine: { color: "rgba(148, 163, 184, 0.35)", labelBackgroundColor: "#171d2c" },
      },
      rightPriceScale: { borderColor: "rgba(255, 255, 255, 0.075)" },
      timeScale: { borderColor: "rgba(255, 255, 255, 0.075)", timeVisible: true, secondsVisible: false, rightOffset: 10 },
      width: container.clientWidth || 720,
      height: container.clientHeight || 380,
    });

    candleSeries = tvChart.addCandlestickSeries({
      upColor: "#00d68f",
      downColor: "#ff4d6a",
      borderUpColor: "#00d68f",
      borderDownColor: "#ff4d6a",
      wickUpColor: "#00d68f",
      wickDownColor: "#ff4d6a",
    });

    kalmanSeries = tvChart.addLineSeries({ color: "#38bdf8", lineWidth: 1.6, priceLineVisible: false, lastValueVisible: false });
    vwapSeries = tvChart.addLineSeries({ color: "#f59e0b", lineWidth: 1.2, lineStyle: 2, priceLineVisible: false, lastValueVisible: false });
    kamaSeries = tvChart.addLineSeries({ color: "#94a3b8", lineWidth: 1.1, priceLineVisible: false, lastValueVisible: false });

    const ro = new ResizeObserver(() => {
      if (tvChart && container.clientWidth > 20 && container.clientHeight > 40) {
        tvChart.applyOptions({ width: container.clientWidth, height: container.clientHeight });
      }
    });
    ro.observe(container);
  }

  async function refreshCandles(sym = focusSymbol, per = periodOverride) {
    if (!sym) return;
    try {
      const qPer = per && per !== "AUTO" ? `&period=${encodeURIComponent(per)}` : "";
      const resp = await fetch(`/api/candles/${encodeURIComponent(sym)}?limit=200${qPer}`);
      if (!resp.ok) return;
      const d = await resp.json();

      const prec = Math.min(5, Math.max(2, Number(d.digits || 2)));
      $("hud-st").textContent = d.supertrend_level ? fmtPrice(d.supertrend_level, prec) : "--";
      $("hud-poc").textContent = d.chip_peak_level ? fmtPrice(d.chip_peak_level, prec) : "--";

      const m = d.micro || {};
      const isTr = m.regime === "TRENDING";
      const regEl = $("chart-regime");
      regEl.textContent = isTr ? T("regime_trend") : T("regime_range");
      regEl.className = `tag ${isTr ? "tag-pos" : "tag-accent"}`;
      $("chart-alpha").textContent = `${m.champion_alpha || "--"} · WR ${Number(m.champion_wr || 0).toFixed(1)}% · PF ${Number(m.champion_pf || 0).toFixed(2)}`;
      $("hud-kalz").textContent = `${Number(m.kalman_z || 0) >= 0 ? "+" : ""}${Number(m.kalman_z || 0).toFixed(2)}`;
      $("hud-ofi").textContent = `${Number(m.ofi || 0) >= 0 ? "+" : ""}${Number(m.ofi || 0).toFixed(2)}`;
      $("hud-ker").textContent = Number(m.ker || 0).toFixed(2);
      $("hud-chop").textContent = Number(m.chop || 50).toFixed(0);
      $("hud-rsi2").textContent = Number(m.rsi_2 || 50).toFixed(0);

      if (candleSeries && d.candles && d.candles.length) {
        tvChart.applyOptions({
          timeScale: { borderColor: "rgba(255, 255, 255, 0.075)", timeVisible: true, secondsVisible: Boolean(d.is_subminute), rightOffset: 10 },
        });
        candleSeries.applyOptions({
          priceFormat: { type: "price", precision: prec, minMove: Number((1 / Math.pow(10, prec)).toFixed(prec)) },
        });
        candleSeries.setData(d.candles);
        kalmanSeries.setData(d.kalman || []);
        vwapSeries.setData(d.vwap || []);
        kamaSeries.setData(d.kama || []);

        const byT = new Map();
        (d.markers || []).forEach((mk) => {
          const isBuy = String(mk.text || "").toUpperCase().startsWith("BUY") || mk.shape === "arrowUp";
          byT.set(mk.time, { ...mk, text: isBuy ? "B" : "S", size: 1 });
        });
        candleSeries.setMarkers(Array.from(byT.values()).sort((a, b) => Number(a.time) - Number(b.time)).slice(-6));

        if (stPriceLine) { candleSeries.removePriceLine(stPriceLine); stPriceLine = null; }
        if (chipPriceLine) { candleSeries.removePriceLine(chipPriceLine); chipPriceLine = null; }
        if (d.supertrend_level) {
          stPriceLine = candleSeries.createPriceLine({
            price: Number(d.supertrend_level), color: "#00d68f", lineWidth: 1, lineStyle: 2, axisLabelVisible: true, title: "ST",
          });
        }
        if (d.chip_peak_level) {
          chipPriceLine = candleSeries.createPriceLine({
            price: Number(d.chip_peak_level), color: "#f59e0b", lineWidth: 1, lineStyle: 1, axisLabelVisible: true, title: "POC",
          });
        }
        tvChart.timeScale().fitContent();
        tvChart.timeScale().scrollToPosition(8, false);
      }
      drawVolumeProfile(d.volume_profile || []);
    } catch (e) {
      console.error("Candle error", e);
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
      ctx.fillStyle = b.pct > 75 ? "rgba(56, 189, 248, 0.55)" : "rgba(148, 163, 184, 0.22)";
      ctx.fillRect(w - bw - 2, y + 1, bw, Math.max(2, rowH - 2));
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
    if (latestState) {
      renderWatchlist(latestState);
      renderExecutionTicket(latestState);
    }
    await refreshCandles(sym, per);
  }

  // ===== TOP BAR =====
  function renderTopbar(state) {
    const hdr = state.header || {};
    const w = state.wallet || {};
    const c = state.compounding || {};
    const s = state.session || {};

    if (!focusSymbol && hdr.focus_symbol) focusSymbol = hdr.focus_symbol;
    else if (hdr.focus_symbol && hdr.focus_symbol !== focusSymbol) focusSymbol = hdr.focus_symbol;

    $("hdr-equity").textContent = fmtUSD(w.mt5_equity);
    const fp = Number(w.mt5_floating_pnl || 0);
    const fpEl = $("hdr-fpnl");
    fpEl.textContent = fmtUSD(fp, true);
    fpEl.className = `mc-v ${fp >= 0 ? "pos" : "neg"}`;

    $("hdr-streak").textContent = `${Number(c.win_streak || 0)}W · ${Number(c.streak_mult || 1).toFixed(2)}x`;

    const pill = $("mt5-status-pill");
    const txt = $("mt5-status-text");
    if (hdr.mt5_connected) {
      pill.className = "conn-badge";
      pill.title = `${hdr.mt5_server} · UTC ${(hdr.utc_time || "").replace(" UTC", "")}`;
      txt.textContent = `MT5 · ${hdr.experts_trade_allowed ? T("algo_on") : T("algo_off")}`;
    } else {
      pill.className = "conn-badge offline";
      txt.textContent = "MT5 Offline";
    }

    $("btn-pairs").textContent = T("btn_pairs")(hdr.active_count || 0);
    const isLive = hdr.mode === "live";
    const mBtn = $("btn-mode-toggle");
    mBtn.textContent = isLive ? T("btn_live") : T("btn_monitor");
    mBtn.className = `btn ${isLive ? "btn-live" : "btn-monitor"}`;

    const kBtn = $("btn-kill");
    kBtn.textContent = hdr.kill_switch ? T("btn_kill_on") : T("btn_kill");
    kBtn.className = `btn btn-kill ${hdr.kill_switch ? "active" : ""}`;
    $("guard-status-tag").textContent = hdr.kill_switch ? T("guard_kill") : T("guard_on");

    // Chart header identity
    $("chart-sym-name").textContent = `${hdr.focus_symbol || "--"}`;
    $("chart-price").textContent = fmtPrice(hdr.focus_price, hdr.focus_digits);
    const tunedTag = $("chart-tuned-tag");
    if (tunedTag) tunedTag.classList.toggle("hidden", !hdr.focus_tuned);

    periodOverride = hdr.period_override || "AUTO";
    document.querySelectorAll("#precision-pills .tf-btn").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-prec") === periodOverride);
    });
  }

  // ===== LEFT RAIL: WATCHLIST =====
  function renderWatchlist(state) {
    const body = $("watchlist-body");
    if (!body) return;
    const hdr = state.header || {};
    const quotes = state.quotes || {};
    const periods = hdr.symbol_periods || {};
    const tunedSet = new Set(hdr.tuned_symbols || ["XAUUSDz", "USTECz", "BTCUSDz"]);
    const qFilter = ($("wl-filter")?.value || "").trim().toUpperCase();

    const bestScore = {};
    (state.score_ladder || []).forEach((r) => {
      if (!bestScore[r.symbol] || r.score > bestScore[r.symbol].score) bestScore[r.symbol] = r;
    });

    const syms = [...(hdr.active_symbols || [])].sort((a, b) => {
      const ta = tunedSet.has(a) ? 1 : 0;
      const tb = tunedSet.has(b) ? 1 : 0;
      if (ta !== tb) return tb - ta;
      return (bestScore[b]?.score || 0) - (bestScore[a]?.score || 0);
    });

    body.innerHTML = syms
      .filter((s) => !qFilter || s.toUpperCase().includes(qFilter))
      .map((s) => {
        const q = quotes[s] || {};
        const r = bestScore[s] || {};
        const sc = Number(r.score || 0);
        const dir = r.side === "sell" ? "DN" : "UP";
        const isAct = s === focusSymbol;
        const isTuned = tunedSet.has(s);
        const scCls = sc >= 60 ? "pos" : sc >= 52 ? "accent" : "muted";
        return `
          <div class="wl-row ${isAct ? "active" : ""}" data-sym="${s}">
            <div class="wl-l">
              <div class="wl-sym-line">
                <span class="wl-sym">${s}</span>
                ${isTuned ? '<span class="wl-tuned-dot" title="Walk-Forward Tuned"></span>' : ""}
              </div>
              <div class="wl-sub">
                <span>${periods[s] || "M5"}</span>
                <span class="${dir === "UP" ? "pos" : "neg"}">${dir}</span>
              </div>
            </div>
            <div class="wl-r">
              <span class="wl-price">${q.mid ? fmtPrice(q.mid, q.digits) : "--"}</span>
              <span class="wl-score-line ${scCls}">${sc ? `${sc.toFixed(0)} pts` : "--"}</span>
            </div>
          </div>`;
      })
      .join("");

    body.querySelectorAll(".wl-row").forEach((el) => {
      el.addEventListener("click", () => switchFocusSymbol(el.getAttribute("data-sym")));
    });
  }

  // ===== RIGHT RAIL: EXECUTION TICKET =====
  let activeTicketData = null;

  function renderExecutionTicket(state) {
    const cards = state.sniper_cards || [];
    const card = cards.find((c) => c.symbol === focusSymbol) || cards[0];
    if (!card) return;
    activeTicketData = card;

    const gEl = $("tk-grade");
    gEl.textContent = card.grade;
    gEl.className = `tag ${card.grade.includes("A+") ? "tag-pos" : card.grade.startsWith("A ") ? "tag-accent" : "tag-neutral"}`;

    const isBuy = card.side === "buy";
    const sEl = $("tk-side-badge");
    sEl.textContent = isBuy ? "LONG" : "SHORT";
    sEl.className = `dir-pill ${card.side}`;
    $("tk-score").textContent = `Score ${card.score}`;

    const mtf = card.mtf || { htf: "UP", m5: "UP", ltf: "UP" };
    $("tk-mtf-dots").innerHTML = `
      <span class="mtf-chip"><i class="m-dot ${mtf.htf === "UP" ? "up" : "dn"}"></i>HTF</span>
      <span class="mtf-chip"><i class="m-dot ${mtf.m5 === "UP" ? "up" : "dn"}"></i>M5</span>
      <span class="mtf-chip"><i class="m-dot ${mtf.ltf === "UP" ? "up" : "dn"}"></i>LTF</span>`;

    $("tk-sl").textContent = fmtPrice(card.sl_price, card.digits);
    $("tk-risk-usd").textContent = `-${fmtUSD(card.risk_usd)}`;
    $("tk-tp1").textContent = fmtPrice(card.tp1_price, card.digits);
    $("tk-be-r").textContent = `+${card.be_trigger_r}R`;
    $("tk-tp2").textContent = fmtPrice(card.tp2_price, card.digits);
    $("tk-tp2-usd").textContent = `+${fmtUSD(card.tp2_usd)}`;

    $("tk-lot").textContent = `${card.lot_size} lot`;
    $("tk-rr").textContent = `1:${card.rr_ratio}`;
    $("tk-oos").textContent = `${card.win_rate_pct}% / PF ${card.profit_factor}`;
    $("tk-alpha").textContent = card.alpha_name;

    const cta = $("btn-sniper-exec");
    cta.className = `btn-primary-exec ${isBuy ? "" : "sell-cta"}`;
    cta.textContent = `${T("btn_exec_sniper")} ${isBuy ? "LONG" : "SHORT"} ${card.symbol} · ${card.lot_size} lot`;
  }

  // ===== RIGHT RAIL: COMPOUNDING COCKPIT =====
  function renderCompounding(state) {
    const comp = state.compounding;
    const sess = state.session;
    const shield = state.news_shield;
    const w = state.wallet || {};
    if (!comp) return;

    const gearEl = $("comp-gear-badge");
    gearEl.textContent = lang === "zh" ? comp.gear_zh : comp.gear_en;
    gearEl.className = `tag ${comp.gear === "HALT" ? "tag-neg" : comp.gear === "DEFENSE" ? "tag-gold" : "tag-pos"}`;

    $("comp-stage-lbl").textContent = lang === "zh" ? comp.stage_zh : comp.stage_en;
    $("comp-pct").textContent = `${comp.progress_pct}%`;
    $("comp-progress-fill").style.width = `${Math.max(3, Math.min(100, comp.progress_pct))}%`;
    $("comp-cur-eq").textContent = fmtUSD(comp.base_equity_usd);
    $("comp-next-target").textContent = `→ $${Number(comp.next_milestone_usd || 1000).toLocaleString("en-US")}`;
    $("comp-risk-usd").textContent = `${comp.effective_risk_pct}% (${fmtUSD(comp.risk_per_trade_usd)})`;
    $("comp-floor-usd").textContent = fmtUSD(comp.protected_floor_usd);
    $("comp-proj-usd").textContent = fmtUSD(comp.projected_30t_usd);
    $("wallet-mt5-free").textContent = fmtUSD(w.mt5_margin_free);

    document.querySelectorAll("#profile-pills .seg-btn").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-prof") === comp.profile);
    });

    if (sess && sess.sessions) {
      const m = {};
      sess.sessions.forEach((x) => { m[x.id] = x; });
      const setS = (id, item, shortZh, shortEn) => {
        const el = $(id);
        if (!el || !item) return;
        el.textContent = lang === "zh" ? shortZh : shortEn;
        el.className = `s-pill ${item.active ? "live" : ""}`;
      };
      setS("sess-pill-asia", m.ASIA, "亚盘", "ASIA");
      setS("sess-pill-ldn", m.LDN, "伦敦", "LDN");
      setS("sess-pill-ny", m.NY, "纽约", "NY");
    }

    if (shield) {
      const sb = $("btn-news-shield");
      sb.textContent = shield.enabled ? T("btn_shield_on") : T("btn_shield_off");
      sb.className = `btn-shield ${shield.enabled ? "on" : "off"}`;
    }

    // Minimal geometric trajectory curve
    const pr = setupHiDPI($("canvas-compound-proj"));
    if (pr && comp.projection) {
      const { ctx, w: cw, h: ch } = pr;
      ctx.clearRect(0, 0, cw, ch);
      const cons = comp.projection.conservative || [];
      const base = comp.projection.baseline || [];
      const opt = comp.projection.optimistic || [];
      if (base.length < 2) return;
      const minV = Math.min(...cons, ...base) * 0.985;
      const maxV = Math.max(...opt, ...base) * 1.015;
      const span = Math.max(maxV - minV, 1);
      const mapY = (v) => ch - 6 - ((v - minV) / span) * (ch - 12);

      ctx.beginPath();
      opt.forEach((v, i) => {
        const x = (i / (opt.length - 1)) * cw;
        if (i === 0) ctx.moveTo(x, mapY(v));
        else ctx.lineTo(x, mapY(v));
      });
      for (let i = cons.length - 1; i >= 0; i--) {
        ctx.lineTo((i / (cons.length - 1)) * cw, mapY(cons[i]));
      }
      ctx.closePath();
      ctx.fillStyle = "rgba(0, 214, 143, 0.10)";
      ctx.fill();

      ctx.beginPath();
      base.forEach((v, i) => {
        const x = (i / (base.length - 1)) * cw;
        if (i === 0) ctx.moveTo(x, mapY(v));
        else ctx.lineTo(x, mapY(v));
      });
      ctx.strokeStyle = "#00d68f";
      ctx.lineWidth = 1.8;
      ctx.stroke();
    }
  }

  // ===== BOTTOM DOCK (POSITIONS / RATIONALE / LOGS / DEALS) =====
  function renderBottomDock(state) {
    const posList = state.trade_tape?.open_mt5_positions || [];
    $("dock-pos-cnt").textContent = String(posList.length);
    $("tape-pos-count").textContent = `${posList.length} OPEN`;

    const posBox = $("open-positions-box");
    if (!posList.length) {
      posBox.innerHTML = `<div class="empty-state">${T("empty_pos")}</div>`;
    } else {
      posBox.innerHTML = `
        <table class="data-table">
          <thead><tr><th>Ticket</th><th>Symbol</th><th>Side</th><th>Size</th><th>Entry</th><th>Current</th><th>SL / TP</th><th>PnL</th><th></th></tr></thead>
          <tbody>
            ${posList.map((p) => {
              const pnl = Number(p.unrealized_pnl_usd || 0);
              return `<tr>
                <td class="muted">#${p.ticket}</td>
                <td><strong>${p.symbol}</strong></td>
                <td class="${p.side === "buy" ? "pos" : "neg"}">${p.side.toUpperCase()}</td>
                <td>${p.volume}</td>
                <td>${p.entry_price}</td>
                <td>${p.current_price}</td>
                <td class="muted">${p.sl_price || "--"} / ${p.tp_price || "--"}</td>
                <td class="${pnl >= 0 ? "pos" : "neg"}"><strong>${fmtUSD(pnl, true)}</strong></td>
                <td><button class="btn btn-kill" style="padding:2px 8px;font-size:10px;" onclick="window.__closeMt5('${p.ticket}')">${T("btn_close")}</button></td>
              </tr>`;
            }).join("")}
          </tbody>
        </table>`;
    }

    // AI Rationale + compact 6-node strip
    const cot = state.ai_rationale ? (lang === "zh" ? state.ai_rationale.zh : state.ai_rationale.en) : "--";
    $("ai-cot-text").textContent = cot;
    $("studio-cot-text").textContent = cot;

    const blocks = state.trading_blocks || [];
    $("mini-pipeline-strip").innerHTML = blocks.map((b) => `
      <div class="mp-node ${b.status}">
        <div class="mp-k"><span>${b.step} ${lang === "zh" ? b.title_zh : b.title_en}</span><span class="${b.status === "ACTIVE" ? "pos" : b.status === "VETO" ? "neg" : "muted"}">${b.status}</span></div>
        <div class="mp-v" title="${b.val}">${b.val}</div>
      </div>`).join("");

    // Execution Logs
    const tagMap = T("tag_map");
    $("agent-log-list").innerHTML = (state.agent_log || []).map((l) => `
      <div class="log-row">
        <span class="log-ts">${l.ts}</span>
        <span class="log-tag ${l.tag}">${tagMap[l.tag] || l.tag}</span>
        <span class="log-mkt">${l.market}</span>
        <span class="log-msg" title="${l.message}">${l.message}</span>
      </div>`).join("");

    // MT5 History Deals
    const deals = state.live_feed || [];
    const dBox = $("deals-table-wrap");
    if (!deals.length) {
      dBox.innerHTML = `<div class="empty-state">${T("empty_deals")}</div>`;
    } else {
      dBox.innerHTML = `
        <table class="data-table">
          <thead><tr><th>Time</th><th>Symbol</th><th>Side</th><th>Size</th><th>Entry</th><th>PnL</th><th>Status</th></tr></thead>
          <tbody>
            ${deals.map((d) => {
              const pnl = Number(d.pnl_usd || 0);
              return `<tr>
                <td class="muted">${d.ts}</td>
                <td><strong>${d.tag}</strong></td>
                <td class="${d.side === "UP" ? "pos" : "neg"}">${d.side}</td>
                <td>${d.volume}</td>
                <td>${d.price}</td>
                <td class="${pnl >= 0 ? "pos" : "neg"}">${fmtUSD(pnl, true)} (${d.pnl_pct}%)</td>
                <td class="muted">${d.status}</td>
              </tr>`;
            }).join("")}
          </tbody>
        </table>`;
    }
  }

  // ===== VIEW 2: VISUAL TRADING BLOCK STUDIO =====
  function renderBlocksStudio(state) {
    const blocks = state.trading_blocks || [];
    const row = $("trading-blocks-row");
    if (row && blocks.length) {
      row.innerHTML = blocks.map((b) => {
        const title = lang === "zh" ? b.title_zh : b.title_en;
        const tog = b.toggleable
          ? `<button class="tb-toggle ${b.enabled ? "" : "off"}" onclick="window.__toggleBlock('${b.id}', ${!b.enabled})">${b.enabled ? "ON" : "OFF"}</button>`
          : "";
        return `
          <div class="tblock ${b.status}">
            <span class="tb-port in"></span>
            <span class="tb-port out"></span>
            <div class="tb-top">
              <span>${b.step} · ${title}</span>
              <div class="tb-top-right">
                ${tog}
                <span class="tag ${b.status === "ACTIVE" ? "tag-pos" : b.status === "VETO" ? "tag-neg" : "tag-neutral"}">${b.status}</span>
              </div>
            </div>
            <div class="tb-val">${b.val}</div>
            <div class="tb-sub">${b.sub}</div>
          </div>`;
      }).join("");
      if (currentView === "blocks") requestAnimationFrame(drawConduits);
    }

    const sGrid = $("sniper-cards-grid");
    const cards = (state.sniper_cards || []).slice(0, 3);
    if (sGrid && cards.length) {
      sGrid.innerHTML = cards.map((c) => {
        const isBuy = c.side === "buy";
        const mtf = c.mtf || { htf: "UP", m5: "UP", ltf: "UP", aligned: 2 };
        return `
          <div class="sniper-card-clean ${c.symbol === focusSymbol ? "active" : ""}">
            <div class="sc-hdr">
              <span class="sc-sym">${c.symbol} <span class="muted" style="font-size:11px;font-weight:500;">${c.period}</span></span>
              <span class="tag ${c.grade.includes("A+") ? "tag-pos" : c.grade.startsWith("A ") ? "tag-accent" : "tag-neutral"}">${c.grade} · ${c.score}</span>
            </div>
            <div class="sc-hdr">
              <span class="sc-price">${fmtPrice(c.entry_price, c.digits)}</span>
              <span class="dir-pill ${c.side}">${isBuy ? "LONG" : "SHORT"}</span>
            </div>
            <div class="tm-row"><span>MTF (${mtf.aligned}/3)</span><span class="tk-mtf"><span class="mtf-chip"><i class="m-dot ${mtf.htf === "UP" ? "up" : "dn"}"></i>H</span><span class="mtf-chip"><i class="m-dot ${mtf.m5 === "UP" ? "up" : "dn"}"></i>M5</span><span class="mtf-chip"><i class="m-dot ${mtf.ltf === "UP" ? "up" : "dn"}"></i>L</span></span></div>
            <div class="tm-row"><span>SL / TP1 / TP2</span><strong>${fmtPrice(c.sl_price, c.digits)} / ${fmtPrice(c.tp1_price, c.digits)} / ${fmtPrice(c.tp2_price, c.digits)}</strong></div>
            <div class="tm-row"><span>1/4 Kelly · OOS WR</span><strong class="pos">${c.lot_size} lot · ${c.win_rate_pct}%</strong></div>
            <div style="display:flex;gap:6px;margin-top:4px;">
              <button class="btn btn-subtle" style="flex:1;" onclick="window.__openInTerminal('${c.symbol}')">${lang === "zh" ? "打开图表" : "Open Chart"}</button>
              <button class="btn btn-accent" style="flex:1;" onclick="window.__sniperExecute('${c.symbol}', '${c.side}')">${lang === "zh" ? "风控执行" : "Execute"}</button>
            </div>
          </div>`;
      }).join("");
    }
  }

  function drawConduits() {
    const canvas = $("tb-node-canvas");
    const svg = $("tb-conduits-svg");
    if (!canvas || !svg) return;
    const nodes = Array.from(canvas.querySelectorAll(".tblock"));
    if (nodes.length < 2) return;
    const r = canvas.getBoundingClientRect();
    if (r.width < 50 || r.height < 50) return;
    svg.setAttribute("viewBox", `0 0 ${r.width} ${r.height}`);
    let html = "";
    for (let i = 0; i < nodes.length - 1; i++) {
      const a = nodes[i].getBoundingClientRect();
      const b = nodes[i + 1].getBoundingClientRect();
      const ax = a.right - r.left, ay = a.top + a.height / 2 - r.top;
      const bx = b.left - r.left, by = b.top + b.height / 2 - r.top;
      let d;
      if (Math.abs(ay - by) < 30) {
        const mx = (ax + bx) / 2;
        d = `M ${ax.toFixed(1)} ${ay.toFixed(1)} C ${mx.toFixed(1)} ${ay.toFixed(1)}, ${mx.toFixed(1)} ${by.toFixed(1)}, ${bx.toFixed(1)} ${by.toFixed(1)}`;
      } else {
        const midY = (ay + by) / 2;
        d = `M ${ax.toFixed(1)} ${ay.toFixed(1)} C ${(ax + 18).toFixed(1)} ${ay.toFixed(1)}, ${(ax + 18).toFixed(1)} ${midY.toFixed(1)}, ${(r.width / 2).toFixed(1)} ${midY.toFixed(1)} S ${(bx - 18).toFixed(1)} ${by.toFixed(1)}, ${bx.toFixed(1)} ${by.toFixed(1)}`;
      }
      const veto = nodes[i].classList.contains("VETO") || nodes[i + 1].classList.contains("VETO");
      const act = nodes[i].classList.contains("ACTIVE") && nodes[i + 1].classList.contains("ACTIVE");
      const col = veto ? "#ff4d6a" : act ? "#00d68f" : "#38bdf8";
      html += `
        <path d="${d}" fill="none" stroke="${col}" stroke-opacity="0.4" stroke-width="1.5" />
        <circle r="2.8" fill="${col}">
          <animateMotion dur="${Math.abs(ay - by) < 30 ? "1.6s" : "2.4s"}" repeatCount="indefinite" path="${d}" />
        </circle>`;
    }
    svg.innerHTML = html;
  }

  // ===== VIEW 3: ALPHA ARENA =====
  function renderArena(state) {
    const arena = state.alpha_arena || [];
    const lb = $("arena-leaderboard-wrap");
    if (lb && arena.length) {
      lb.innerHTML = `
        <table class="data-table">
          <thead>
            <tr>
              <th>#</th>
              <th>${lang === "zh" ? "策略引擎" : "Alpha Engine"}</th>
              <th>${lang === "zh" ? "平均胜率" : "Avg WR"}</th>
              <th>${lang === "zh" ? "样本外 OOS" : "OOS WR"}</th>
              <th>PF</th>
              <th>${lang === "zh" ? "平均收益" : "Avg Return"}</th>
              <th>Max DD</th>
              <th>${lang === "zh" ? "夺冠数" : "Crowns"}</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            ${arena.map((r, i) => `
              <tr class="${i === 0 ? "champ-row" : ""}">
                <td>${i + 1}</td>
                <td><strong>${r.alpha_name}</strong> ${r.is_pinned ? '<span class="tag tag-accent">PIN</span>' : ""}</td>
                <td><span class="wr-bar"><span class="wr-fill" style="width:${Math.min(100, r.avg_win_rate)}%"></span></span><strong class="${r.avg_win_rate >= 55 ? "pos" : "muted"}">${r.avg_win_rate}%</strong></td>
                <td class="${r.avg_oos_wr >= 55 ? "pos" : "muted"}"><strong>${r.avg_oos_wr}%</strong></td>
                <td class="accent">${r.avg_pf}</td>
                <td class="${r.avg_return_pct >= 0 ? "pos" : "neg"}">${r.avg_return_pct >= 0 ? "+" : ""}${r.avg_return_pct}%</td>
                <td class="neg">-${r.avg_max_dd}%</td>
                <td>${r.champion_count} / ${r.symbols_tested}</td>
                <td><button class="btn btn-subtle" style="padding:3px 9px;" onclick="window.__pinAlpha('${r.alpha_name}')">${T("btn_pin")}</button></td>
              </tr>`).join("")}
          </tbody>
        </table>`;
    }

    const tWrap = $("arena-tuned-cards");
    const tuned = state.tuned_profiles || [];
    if (tWrap && tuned.length) {
      tWrap.innerHTML = tuned.map((p) => {
        const foc = p.symbol === focusSymbol;
        return `
          <div class="sniper-card-clean ${foc ? "active" : ""}">
            <div class="sc-hdr">
              <span class="sc-sym">${p.symbol} <span class="tag tag-gold">${p.asset_class}</span></span>
              <span class="tag tag-pos">OOS ${p.wf_m5_oos_wr}% · PF ${p.wf_m5_oos_pf}</span>
            </div>
            <div class="tm-row"><span>M5 Champion</span><strong class="pos">${p.primary_alpha_m5}</strong></div>
            <div class="tm-row"><span>M1 / Tick</span><strong class="accent">${p.primary_alpha_fast} (${p.wf_m1_oos_wr}%)</strong></div>
            <div class="tm-row"><span>Params</span><strong>ST ${p.supertrend_mult}x · SL ${p.sl_atr_mult} / TP ${p.tp_atr_mult} · BE +${p.be_trigger_r}R</strong></div>
            <p class="muted" style="font-size:11px;line-height:1.5;">${lang === "zh" ? p.tuning_note_zh : p.tuning_note_en}</p>
            <button class="btn ${foc ? "btn-live" : "btn-accent"}" onclick="window.__applyTuned('${p.symbol}')">${foc ? (lang === "zh" ? "当前焦点" : "Active") : (lang === "zh" ? "应用并打开图表" : "Apply & Open Chart")}</button>
          </div>`;
      }).join("");
    }
  }

  // ===== VIEW 4: DEEP QUANT MATRIX =====
  function renderMatrix(state) {
    if (currentView !== "matrix") return;
    const w = state.wallet || {};
    $("wallet-mt5-bal").textContent = fmtUSD(w.mt5_balance);
    $("wallet-mt5-eq").textContent = fmtUSD(w.mt5_equity);
    $("wallet-hist-pnl").textContent = fmtUSD(w.mt5_history_pnl, true);
    $("wallet-winrate").textContent = `WR ${Number(w.win_rate_pct || 0).toFixed(1)}%`;

    const sp = setupHiDPI($("canvas-wallet-spark"));
    if (sp) {
      const { ctx, w: cw, h: ch } = sp;
      ctx.clearRect(0, 0, cw, ch);
      const pts = (w.equity_sparkline || []).map((x) => Number(x.mt5_equity || 0)).filter((v) => v > 0);
      if (pts.length >= 2) {
        const min = Math.min(...pts), max = Math.max(...pts), span = Math.max(max - min, 0.5);
        ctx.beginPath();
        pts.forEach((v, i) => {
          const x = (i / (pts.length - 1)) * cw;
          const y = ch - 4 - ((v - min) / span) * (ch - 8);
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        });
        ctx.strokeStyle = "#38bdf8"; ctx.lineWidth = 1.6; ctx.stroke();
      }
    }

    const outcomes = w.outcomes_matrix || [];
    let omHtml = "";
    for (let i = 0; i < 36; i++) {
      const it = outcomes[i];
      omHtml += it
        ? `<div class="om-cell ${it.win ? "win" : "loss"}" title="${it.symbol} ${fmtUSD(it.pnl_usd, true)}">${it.win ? "+" : "-"}</div>`
        : `<div class="om-cell">·</div>`;
    }
    $("outcome-matrix").innerHTML = omHtml;

    // Entanglement
    const ent = state.entanglement_map;
    if (ent) {
      $("ent-avg-corr").textContent = `AVG |ρ| ${Number(ent.avg_corr || 0).toFixed(2)}`;
      const rr = setupHiDPI($("canvas-entanglement"));
      if (rr && ent.nodes?.length) {
        const { ctx, w: cw, h: ch } = rr;
        ctx.clearRect(0, 0, cw, ch);
        const cx = cw / 2, cy = ch / 2, rad = Math.min(cw, ch) * 0.36;
        [0.4, 0.75, 1].forEach((f) => {
          ctx.beginPath(); ctx.arc(cx, cy, rad * f, 0, Math.PI * 2);
          ctx.strokeStyle = "rgba(255,255,255,0.06)"; ctx.stroke();
        });
        const pos = {};
        ent.nodes.forEach((n) => { pos[n.id] = { x: cx + Math.cos(n.angle) * rad, y: cy + Math.sin(n.angle) * rad }; });
        (ent.edges || []).forEach((e) => {
          const a = pos[e.source], b = pos[e.target];
          if (!a || !b) return;
          ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y);
          ctx.strokeStyle = e.positive ? `rgba(56,189,248,${0.12 + Math.abs(e.corr) * 0.5})` : `rgba(255,77,106,${0.12 + Math.abs(e.corr) * 0.5})`;
          ctx.stroke();
        });
        ent.nodes.forEach((n) => {
          const p = pos[n.id];
          ctx.beginPath(); ctx.arc(p.x, p.y, 4, 0, Math.PI * 2);
          ctx.fillStyle = n.last_ret_pct >= 0 ? "#00d68f" : "#ff4d6a"; ctx.fill();
          ctx.fillStyle = "#94a3b8"; ctx.font = "10px monospace"; ctx.textAlign = "center";
          ctx.fillText(n.id, cx + Math.cos(n.angle) * (rad + 16), cy + Math.sin(n.angle) * (rad + 16) + 3);
        });
      }
    }

    // Microfish
    const mf = state.microfish;
    if (mf && mf.agents) {
      $("microfish-consensus").textContent = `${mf.consensus_direction || "UP"} · ${Math.round(mf.consensus_score || 50)}`;
      $("torus-tag").textContent = `${focusSymbol} · ${Math.round(mf.consensus_score || 50)}`;
      $("agent-tracks").innerHTML = ["TAPE", "FLOW", "BOOK", "MM", "ARB", "MACRO"].map((k) => {
        const sc = Number(mf.agents[k]?.score || 50);
        const col = sc >= 60 ? "#00d68f" : sc >= 50 ? "#38bdf8" : "#ff4d6a";
        return `<div class="track-row"><span class="muted">${k}</span><div class="track-bar"><div class="track-fill" style="width:${sc}%;background:${col}"></div></div><span class="mono">${sc.toFixed(0)}</span></div>`;
      }).join("");
    }

    // Watch River stacked
    const river = state.watch_river || [];
    const rs = setupHiDPI($("canvas-river-stacked"));
    if (rs && river.length) {
      const { ctx, w: cw, h: ch } = rs;
      ctx.clearRect(0, 0, cw, ch);
      const cols = river.slice(-34), bw = (cw - 8) / cols.length;
      const pal = ["#1e3a8a", "#2563eb", "#38bdf8", "#00d68f", "#f59e0b"];
      cols.forEach((b, i) => {
        const segs = b.segments || [0.2, 0.2, 0.2, 0.2, 0.2];
        let y = ch - 2;
        segs.forEach((s, si) => {
          const sh = Math.max(2, s * (ch - 6));
          y -= sh;
          ctx.fillStyle = pal[si % pal.length];
          ctx.fillRect(4 + i * bw, y, Math.max(2, bw - 2), sh - 1);
        });
      });
    }

    // Edge Oscillator
    const edge = state.edge_oscillator;
    if (edge && edge.current) {
      const c = edge.current;
      $("edge-sharp-tag").textContent = `${c.direction || "UP"} SHARP`;
      $("edge-val-main").textContent = `${c.edge_cents >= 0 ? "+" : ""}${Number(c.edge_cents || 0).toFixed(2)}¢`;
      $("edge-val-main").className = `edge-big ${c.edge_cents >= 0 ? "pos" : "neg"}`;
      $("edge-val-opp").textContent = `${Number(c.opp_edge_cents || 0).toFixed(2)}¢`;
      $("edge-val-prob").textContent = Number(c.model_prob || 0.5).toFixed(3);
      $("edge-val-vel").textContent = Number(c.velocity || 500).toFixed(1);
      const er = setupHiDPI($("canvas-edge"));
      const hist = edge.history || [];
      if (er && hist.length >= 2) {
        const { ctx, w: cw, h: ch } = er;
        ctx.clearRect(0, 0, cw, ch);
        const mapY = (p) => ch - 8 - ((Math.max(0.32, Math.min(0.68, p)) - 0.32) / 0.36) * (ch - 16);
        [{ k: "model", c: "#38bdf8" }, { k: "book", c: "#f59e0b" }, { k: "sharp", c: "#00d68f" }].forEach((s) => {
          ctx.beginPath();
          hist.forEach((pt, i) => {
            const x = (i / (hist.length - 1)) * cw;
            if (i === 0) ctx.moveTo(x, mapY(pt[s.k])); else ctx.lineTo(x, mapY(pt[s.k]));
          });
          ctx.strokeStyle = s.c; ctx.lineWidth = 1.5; ctx.stroke();
        });
      }
    }

    // Monte Carlo
    const mc = state.monte_carlo;
    if (mc) {
      $("mc-ptp").textContent = Number(mc.prob_tp || 0.5).toFixed(2);
      $("mc-psl").textContent = Number(mc.prob_sl || 0.5).toFixed(2);
      $("mc-sharpe").textContent = Number(mc.mc_sharpe || 0).toFixed(2);
      $("mc-ev").textContent = `${Number(mc.ev_pct || 0) >= 0 ? "+" : ""}${Number(mc.ev_pct || 0).toFixed(1)}%`;
      $("mc-hold").textContent = mc.hold_time_str || "2:30";
      $("mc-var").textContent = `${Number(mc.tail_var_pct || 0).toFixed(1)}%`;
      const mr = setupHiDPI($("canvas-mc"));
      if (mr) {
        const { ctx, w: cw, h: ch } = mr;
        ctx.clearRect(0, 0, cw, ch);
        const all = [...(mc.paths_up || []), ...(mc.paths_dn || [])];
        if (all.length) {
          let minV = -0.5, maxV = 0.5;
          all.forEach((p) => p.forEach((v) => { if (v < minV) minV = v; if (v > maxV) maxV = v; }));
          const span = Math.max(maxV - minV, 0.2);
          const mapY = (v) => ch - 6 - ((v - minV) / span) * (ch - 12);
          (mc.paths_dn || []).forEach((p) => {
            ctx.beginPath(); p.forEach((v, i) => i ? ctx.lineTo((i / (p.length - 1)) * cw, mapY(v)) : ctx.moveTo(0, mapY(v)));
            ctx.strokeStyle = "rgba(255,77,106,0.32)"; ctx.stroke();
          });
          (mc.paths_up || []).forEach((p) => {
            ctx.beginPath(); p.forEach((v, i) => i ? ctx.lineTo((i / (p.length - 1)) * cw, mapY(v)) : ctx.moveTo(0, mapY(v)));
            ctx.strokeStyle = "rgba(0,214,143,0.35)"; ctx.stroke();
          });
        }
      }
    }

    // Score Mix & Trade Tape
    const mix = state.score_mix;
    if (mix) {
      const bands = mix.bands || [];
      const br = setupHiDPI($("canvas-score-bands"));
      if (br && bands.length) {
        const { ctx, w: cw, h: ch } = br;
        ctx.clearRect(0, 0, cw, ch);
        const maxB = Math.max(...bands, 1), bw = cw / bands.length;
        bands.forEach((cnt, i) => {
          const bh = Math.max(2, (cnt / maxB) * (ch - 6));
          ctx.fillStyle = i >= 7 ? "#00d68f" : i >= 5 ? "#38bdf8" : "#64748b";
          ctx.fillRect(i * bw + 1, ch - bh, Math.max(3, bw - 3), bh);
        });
      }
    }
    const tape = state.trade_tape;
    const tr = setupHiDPI($("canvas-trade-tape"));
    if (tr && tape) {
      const { ctx, w: cw, h: ch } = tr;
      ctx.clearRect(0, 0, cw, ch);
      const pts = (tape.stream || []).filter((p) => Number(p.price) > 0);
      if (pts.length >= 2) {
        const pr = pts.map((p) => p.price), min = Math.min(...pr), max = Math.max(...pr), span = Math.max(max - min, 0.0001);
        ctx.beginPath();
        pts.forEach((p, i) => {
          const x = (i / (pts.length - 1)) * (cw - 12) + 6;
          const y = ch - 8 - ((p.price - min) / span) * (ch - 16);
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        });
        ctx.strokeStyle = "#38bdf8"; ctx.lineWidth = 1.4; ctx.stroke();
      }
    }
  }

  function animateTorus() {
    torusAngle += 0.014;
    if (currentView === "matrix") {
      const res = setupHiDPI($("canvas-torus"));
      if (res) {
        const { ctx, w, h } = res;
        ctx.clearRect(0, 0, w, h);
        const cx = w / 2, cy = h / 2, R = Math.min(w, h) * 0.34, r = R * 0.44;
        for (let i = 0; i < 160; i++) {
          const u = (i / 160) * Math.PI * 2 * 5 + torusAngle;
          const v = (i / 160) * Math.PI * 2 * 3 - torusAngle * 0.6;
          const x3 = (R + r * Math.cos(v)) * Math.cos(u);
          const y3 = (R + r * Math.cos(v)) * Math.sin(u);
          const z3 = r * Math.sin(v);
          const sc = 180 / (220 + z3);
          ctx.beginPath();
          ctx.arc(cx + x3 * sc, cy + y3 * sc * 0.72, 1.4, 0, Math.PI * 2);
          ctx.fillStyle = z3 >= 0 ? "rgba(56,189,248,0.65)" : "rgba(0,214,143,0.45)";
          ctx.fill();
        }
      }
    }
    requestAnimationFrame(animateTorus);
  }

  function applyState(state) {
    latestState = state;
    renderTopbar(state);
    renderWatchlist(state);
    renderExecutionTicket(state);
    renderCompounding(state);
    renderBottomDock(state);
    renderBlocksStudio(state);
    renderArena(state);
    renderMatrix(state);

    const now = Date.now();
    const interval = state.header?.is_subminute ? 1800 : 6000;
    if (now - lastCandleFetch > interval && focusSymbol) {
      lastCandleFetch = now;
      refreshCandles(focusSymbol, periodOverride);
    }
  }

  // ===== MODALS (PAIRS / ALPHA LAB / PIPELINE) =====
  async function openPairsModal() {
    $("modal-pairs").classList.remove("hidden");
    const r = await fetch("/api/symbols");
    symbolsCatalogCache = await r.json();
    modalSelectedSet = new Set(symbolsCatalogCache.active_symbols || []);
    renderPairsModal();
  }

  function renderPairsModal() {
    if (!symbolsCatalogCache) return;
    const q = ($("pairs-search-input").value || "").trim().toUpperCase();
    const openCharts = symbolsCatalogCache.open_charts || [];
    const catalog = symbolsCatalogCache.catalog || [];
    $("pairs-selected-summary").textContent = `${modalSelectedSet.size} selected`;

    const drawGrid = (elId, list, isOpen) => {
      $(elId).innerHTML = list.map((c) => {
        const chk = modalSelectedSet.has(c.symbol);
        return `<div class="pair-item ${chk ? "checked" : ""}" data-pair="${c.symbol}">
          <div class="pair-top"><span>${chk ? "✓ " : ""}${c.symbol}</span><span class="tag tag-neutral">${isOpen ? c.period : c.category || "MT5"}</span></div>
          <div class="pair-sub">${c.description || ""}</div>
          ${isOpen && c.bid ? `<div class="pair-quote">${fmtPrice(c.bid, c.digits)}</div>` : ""}
        </div>`;
      }).join("");
      $(elId).querySelectorAll(".pair-item").forEach((el) => {
        el.addEventListener("click", () => {
          const s = el.getAttribute("data-pair");
          if (modalSelectedSet.has(s)) modalSelectedSet.delete(s); else modalSelectedSet.add(s);
          renderPairsModal();
        });
      });
    };
    const openSet = new Set(openCharts.map((x) => x.symbol));
    drawGrid("pairs-open-grid", openCharts.filter((c) => !q || c.symbol.toUpperCase().includes(q)), true);
    drawGrid("pairs-catalog-grid", catalog.filter((c) => !openSet.has(c.symbol) && (!q || c.symbol.toUpperCase().includes(q))).slice(0, 60), false);
  }

  async function openAlphaLabModal() {
    $("modal-alpha").classList.remove("hidden");
    alphaLabPeriod = periodOverride !== "AUTO" ? periodOverride : "M5";
    document.querySelectorAll("#alpha-lab-prec-pills .tf-btn").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-aprec") === alphaLabPeriod);
    });
    await runAlphaExploration();
  }

  async function runAlphaExploration() {
    const btn = $("btn-run-alpha-explore");
    btn.textContent = T("btn_exploring");
    try {
      const r = await fetch(`/api/alpha/explore?symbol=${encodeURIComponent(focusSymbol || "USTECz")}&period=${encodeURIComponent(alphaLabPeriod)}`);
      const d = await r.json();
      $("alpha-lab-sym-lbl").textContent = `${d.symbol} · ${d.period} (${d.bars_analyzed} bars)`;
      $("alpha-lab-summary").innerHTML = `
        <div class="tm-row"><strong>Champion: ${d.champion_alpha}</strong><strong class="pos">WR ${d.win_rate_pct}% · OOS ${d.oos_win_rate_pct}% · PF ${d.profit_factor}</strong></div>
        <div class="muted" style="font-size:11px;margin-top:4px;">Combos ${d.combos_tested} · Sharpe ${d.sharpe} · MaxDD -${d.max_dd_pct}% · Active: ${d.pinned_alpha}</div>`;
      $("alpha-lab-table-wrap").innerHTML = `
        <table class="data-table">
          <thead><tr><th>Strategy</th><th>Win Rate</th><th>OOS WR</th><th>PF</th><th>Return</th><th>Max DD</th><th>Trades</th><th></th></tr></thead>
          <tbody>
            ${(d.leaderboard || []).map((x) => `
              <tr class="${x.is_champion ? "champ-row" : ""}">
                <td><strong>${x.alpha_name}</strong></td>
                <td class="${x.win_rate_pct >= 55 ? "pos" : "muted"}">${x.win_rate_pct}%</td>
                <td class="${x.oos_win_rate_pct >= 55 ? "pos" : "muted"}">${x.oos_win_rate_pct}%</td>
                <td class="accent">${x.profit_factor}</td>
                <td class="${x.return_pct >= 0 ? "pos" : "neg"}">${x.return_pct >= 0 ? "+" : ""}${x.return_pct}%</td>
                <td class="neg">-${x.max_dd_pct}%</td>
                <td>${x.trades}</td>
                <td><button class="btn btn-subtle" style="padding:2px 8px;" onclick="window.__pinAlpha('${x.alpha_name}')">${T("btn_pin")}</button></td>
              </tr>`).join("")}
          </tbody>
        </table>`;
    } finally {
      btn.textContent = T("btn_run_explore");
    }
  }

  async function openPipelineModal() {
    $("modal-pipeline").classList.remove("hidden");
    const r = await fetch("/api/pipeline/health");
    const d = await r.json();
    const mt5 = d.mcp?.mt5_terminal || {};
    const m = d.modules || {};
    $("pipeline-content").innerHTML = `
      <div class="pipe-card" style="border-color:rgba(56,189,248,0.35)">
        <div class="pipe-title"><span>MT5 MCP Bridge (${d.open_charts_count} Open Charts)</span><span class="${mt5.connected ? "pos" : "neg"}">${mt5.connected ? "CONNECTED" : "OFFLINE"}</span></div>
        <div class="pipe-meta">${mt5.server} · Equity ${fmtUSD(mt5.equity_usd)} · Ping ${mt5.ping_ms}ms · Algo Toolbar: <strong>${mt5.experts_trade_allowed ? "ON" : "LOCKED"}</strong></div>
      </div>
      <div class="pipe-grid">
        ${Object.entries(m).map(([k, v]) => `<div class="pipe-card"><div class="pipe-title"><span>${k}</span><span class="pos">ACTIVE</span></div><div class="pipe-meta">${JSON.stringify(v).slice(0, 110)}</div></div>`).join("")}
      </div>`;
  }

  // ===== VIEW 1.5: AI QUANTITATIVE ANALYST & LIVE POSITION ADVISOR =====
  let aiSymbol = "";
  let latestAiData = null;

  async function loadAiAnalysis(sym = null, force = false) {
    const target = sym || aiSymbol || focusSymbol || "USTECz";
    aiSymbol = target;
    const btn = $("btn-ai-refresh");
    if (btn) btn.textContent = lang === "zh" ? "分析中..." : "Analyzing...";
    try {
      const r = await fetch(`/api/ai/analysis?symbol=${encodeURIComponent(target)}&force=${force ? "true" : "false"}`);
      if (!r.ok) return;
      latestAiData = await r.json();
      renderAiAnalysis(latestAiData);
    } catch (e) {
      console.error("AI analysis fetch error", e);
    } finally {
      if (btn) btn.textContent = T("btn_ai_refresh");
    }
  }

  function renderAiAnalysis(data) {
    if (!data || !data.market) return;
    const m = data.market;
    const pa = data.positions_advisor || { positions: [] };
    const dig = m.digits || 2;

    $("ai-sym-title").textContent = `${m.symbol} · ${fmtPrice(m.price, dig)}`;
    $("ai-gen-time").textContent = m.generated_at || "--";

    // Quick symbol pills (tuned 3 + any open position symbols + focus)
    const quickSet = new Set(["USTECz", "XAUUSDz", "BTCUSDz"]);
    if (focusSymbol) quickSet.add(focusSymbol);
    (pa.positions || []).forEach((p) => quickSet.add(p.symbol));
    $("ai-quick-syms").innerHTML = Array.from(quickSet)
      .map((s) => `<button class="tf-btn ${s === m.symbol ? "active" : ""}" onclick="window.__selectAiSym('${s}')">${s}</button>`)
      .join("");

    // Executive Briefing
    const comp = m.composite || {};
    const bCls = comp.bias === "BULL" ? "tag-pos" : comp.bias === "BEAR" ? "tag-neg" : "tag-neutral";
    const cb = $("ai-comp-badge");
    cb.textContent = `${comp.bias} · ${lang === "zh" ? "多" : "Bull"} ${comp.bull_prob}% / ${lang === "zh" ? "空" : "Bear"} ${comp.bear_prob}%`;
    cb.className = `tag ${bCls}`;

    const mb = $("ai-mtf-badge");
    mb.textContent = comp.mtf_aligned
      ? (lang === "zh" ? "短中线方向共振" : "MTF ALIGNED")
      : (lang === "zh" ? "短中线存在分歧" : "MTF DIVERGENCE");
    mb.className = `tag ${comp.mtf_aligned ? "tag-pos" : "tag-gold"}`;
    $("ai-champ-badge").textContent = `${comp.champion_alpha} (${comp.champion_wr}% WR)`;
    $("ai-narrative-text").textContent = lang === "zh" ? m.narrative.zh : m.narrative.en;

    // Probability Cards helper
    const renderProbCard = (elId, title, tf) => {
      const el = $(elId);
      if (!el || !tf) return;
      const cls = tf.bias === "BULL" ? "tag-pos" : tf.bias === "BEAR" ? "tag-neg" : "tag-neutral";
      el.innerHTML = `
        <div class="prob-head">
          <span class="pane-title">${title} (${tf.period})</span>
          <span class="tag ${cls}">${tf.bias} · ${tf.regime === "TRENDING" ? T("regime_trend") : T("regime_range")}</span>
        </div>
        <div class="prob-nums">
          <span class="prob-big pos">${lang === "zh" ? "看多" : "BULL"} ${tf.bull_prob}%</span>
          <span class="muted">${lang === "zh" ? "震荡" : "NEUT"} ${tf.neutral_prob}%</span>
          <span class="prob-big neg">${lang === "zh" ? "看空" : "BEAR"} ${tf.bear_prob}%</span>
        </div>
        <div class="prob-bar">
          <div class="pb-bull" style="width:${tf.bull_prob}%"></div>
          <div class="pb-neut" style="width:${tf.neutral_prob}%"></div>
          <div class="pb-bear" style="width:${tf.bear_prob}%"></div>
        </div>
        <div class="tk-meta-grid" style="margin-bottom:0;">
          <div class="tm-row"><span>Kalman Z / OFI</span><strong>${tf.kalman_z >= 0 ? "+" : ""}${tf.kalman_z}σ · ${tf.ofi >= 0 ? "+" : ""}${tf.ofi}</strong></div>
          <div class="tm-row"><span>ADX / KER / CHOP</span><strong>${tf.adx} · ${tf.ker} · ${tf.chop}</strong></div>
          <div class="tm-row"><span>SuperTrend / RSI(14)</span><strong>${fmtPrice(tf.supertrend, dig)} · ${tf.rsi_14}</strong></div>
        </div>`;
    };
    renderProbCard("ai-prob-short", lang === "zh" ? "短线多空概率" : "Short-Term Probability", m.short_term);
    renderProbCard("ai-prob-med", lang === "zh" ? "中线多空概率" : "Medium-Term Probability", m.medium_term);

    // Key Levels Card
    const lv = m.medium_term?.levels?.r1 ? m.medium_term.levels : (m.short_term?.levels || {});
    $("ai-levels-card").innerHTML = `
      <div class="prob-head">
        <span class="pane-title">${lang === "zh" ? "关键支撑 / 阻力与筹码位" : "Key Support / Resistance"}</span>
        <span class="tag tag-accent">${m.symbol}</span>
      </div>
      <div class="levels-list">
        <div class="level-pill"><span class="neg">R2</span><strong>${lv.r2 ? fmtPrice(lv.r2, dig) : "--"}</strong></div>
        <div class="level-pill"><span class="neg">R1</span><strong>${lv.r1 ? fmtPrice(lv.r1, dig) : "--"}</strong></div>
        <div class="level-pill"><span class="accent">Pivot</span><strong>${lv.pivot ? fmtPrice(lv.pivot, dig) : "--"}</strong></div>
        <div class="level-pill"><span class="warn">POC</span><strong>${lv.poc ? fmtPrice(lv.poc, dig) : "--"}</strong></div>
        <div class="level-pill"><span class="pos">S1</span><strong>${lv.s1 ? fmtPrice(lv.s1, dig) : "--"}</strong></div>
        <div class="level-pill"><span class="pos">S2</span><strong>${lv.s2 ? fmtPrice(lv.s2, dig) : "--"}</strong></div>
      </div>`;

    // Dual Trade Plans (Short-Term M5 vs Medium-Term H1)
    const renderPlanCard = (elId, title, pl) => {
      const el = $(elId);
      if (!el || !pl) return;
      const isBuy = pl.side === "buy";
      const actCls = pl.action === "LONG" ? "buy" : pl.action === "SHORT" ? "sell" : "";
      const confCls = pl.confidence.startsWith("A") ? "tag-pos" : pl.confidence === "B" ? "tag-accent" : "tag-neutral";
      el.innerHTML = `
        <div class="prob-head">
          <span class="pane-title">${title} (${pl.period})</span>
          <div style="display:flex;gap:6px;align-items:center;">
            <span class="tag ${confCls}">${lang === "zh" ? "置信度" : "Grade"} ${pl.confidence}</span>
            <span class="dir-pill ${actCls}">${pl.action}</span>
          </div>
        </div>
        <div class="tm-row" style="margin-bottom:4px;"><span>${lang === "zh" ? "建议入场区间" : "Entry Zone"}</span><strong class="accent">${pl.entry_zone}</strong></div>
        <div class="plan-levels-4">
          <div class="lv-box"><span class="lv-k">SL</span><span class="lv-v neg">${fmtPrice(pl.sl_price, dig)}</span><span class="lv-sub muted">-${fmtUSD(pl.risk_usd)}</span></div>
          <div class="lv-box"><span class="lv-k">TP1 · BE</span><span class="lv-v accent">${fmtPrice(pl.tp1_price, dig)}</span><span class="lv-sub muted">+${pl.be_trigger_r}R 50%</span></div>
          <div class="lv-box"><span class="lv-k">TP2</span><span class="lv-v pos">${fmtPrice(pl.tp2_price, dig)}</span><span class="lv-sub muted">+${fmtUSD(pl.reward_usd)}</span></div>
          <div class="lv-box"><span class="lv-k">TP3</span><span class="lv-v pos">${fmtPrice(pl.tp3_price, dig)}</span><span class="lv-sub muted">Runner</span></div>
        </div>
        <div class="tk-meta-grid" style="margin-bottom:0;">
          <div class="tm-row"><span>${T("tm_lot")}</span><strong>${pl.lot_size} lot</strong></div>
          <div class="tm-row"><span>${T("tm_rr")}</span><strong class="pos">1:${pl.rr_ratio}</strong></div>
        </div>
        <div class="plan-inv">${lang === "zh" ? pl.invalidation_zh : pl.invalidation_en}</div>
        <div style="display:flex;gap:8px;">
          <button class="btn btn-subtle" style="flex:1;" onclick="window.__openInTerminal('${m.symbol}')">${lang === "zh" ? "切回图表查看" : "Open Chart"}</button>
          <button class="btn ${isBuy ? "btn-live" : "btn-kill"}" style="flex:1;" onclick="window.__sniperExecute('${m.symbol}', '${pl.side}')">${lang === "zh" ? "按计划风控执行" : "Execute Plan"}</button>
        </div>`;
    };
    renderPlanCard("ai-plan-short", lang === "zh" ? "短线狙击交易计划" : "Short-Term Sniper Plan", m.plans.short_term);
    renderPlanCard("ai-plan-med", lang === "zh" ? "中线波段交易计划" : "Medium-Term Swing Plan", m.plans.medium_term);

    // Chart Patterns
    const pats = m.patterns || [];
    $("ai-pattern-cnt").textContent = String(pats.length);
    $("ai-patterns-list").innerHTML = pats.length
      ? pats.map((p) => {
          const bTag = p.bias === "BULL" ? "tag-pos" : p.bias === "BEAR" ? "tag-neg" : "tag-neutral";
          return `
            <div class="pat-item">
              <div class="pat-top">
                <span class="pat-name">${lang === "zh" ? p.name_zh : p.name_en}</span>
                <div style="display:flex;gap:5px;align-items:center;">
                  <span class="tag tag-neutral">${p.tf}</span>
                  <span class="tag ${bTag}">${p.bias} · ${fmtPrice(p.level, dig)}</span>
                </div>
              </div>
              <div class="pat-desc">${lang === "zh" ? p.detail_zh : p.detail_en}</div>
            </div>`;
        }).join("")
      : `<div class="empty-state">${lang === "zh" ? "当前无显著反转形态，市场按均线结构平稳运行" : "No extreme reversal patterns detected"}</div>`;

    // Technical Indicator Matrix (M5 vs H1)
    const sInds = m.short_term?.indicators || [];
    const mInds = m.medium_term?.indicators || [];
    const sigBadge = (sig) => `<span class="tag ${sig === "BULL" ? "tag-pos" : sig === "BEAR" ? "tag-neg" : "tag-neutral"}">${sig}</span>`;
    $("ai-indicators-wrap").innerHTML = `
      <table class="data-table">
        <thead><tr><th>Indicator</th><th>M5 (${lang === "zh" ? "短线" : "Short"})</th><th></th><th>H1 (${lang === "zh" ? "中线" : "Med"})</th><th></th></tr></thead>
        <tbody>
          ${sInds.map((si, idx) => {
            const mi = mInds[idx] || { value: "--", signal: "NEUTRAL" };
            return `<tr>
              <td class="muted">${si.name}</td>
              <td>${si.value}</td>
              <td>${sigBadge(si.signal)}</td>
              <td>${mi.value}</td>
              <td>${sigBadge(mi.signal)}</td>
            </tr>`;
          }).join("")}
        </tbody>
      </table>`;

    // Live Open MT5 Positions Advisor
    const pStatus = $("ai-port-status-tag");
    pStatus.textContent = pa.status || "FLAT";
    pStatus.className = `tag ${pa.status === "HIGH_RISK" ? "tag-neg" : pa.status === "HEALTHY" ? "tag-pos" : "tag-neutral"}`;

    const banner = $("ai-port-banner");
    banner.className = `clean-card ai-port-banner ${pa.status || ""}`;
    banner.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;">
        <span>${lang === "zh" ? pa.summary_zh : pa.summary_en}</span>
        <span class="mono muted">${lang === "zh" ? "组合 1-ATR 敞口" : "1-ATR Exposure"}: <strong class="${pa.total_1atr_pct > 4 ? "neg" : "pos"}">${fmtUSD(pa.total_1atr_usd)} (${pa.total_1atr_pct}%)</strong></span>
      </div>`;

    const pGrid = $("ai-pos-cards");
    const posList = pa.positions || [];
    if (!posList.length) {
      pGrid.innerHTML = `<div class="clean-card empty-state" style="grid-column:1/-1;">${T("empty_pos")}</div>`;
    } else {
      pGrid.innerHTML = posList.map((p) => {
        const gCls = p.risk_grade === "CRITICAL" || p.risk_grade === "DANGER" ? "tag-neg" : p.risk_grade === "HEALTHY" ? "tag-pos" : "tag-gold";
        const reasons = lang === "zh" ? p.reasons_zh : p.reasons_en;
        return `
          <div class="pos-adv-card ${p.risk_grade}">
            <div class="sc-hdr">
              <div style="display:flex;align-items:center;gap:8px;">
                <span class="sc-sym">${p.symbol}</span>
                <span class="dir-pill ${p.side}">${p.side.toUpperCase()} ${p.volume}</span>
                <span class="muted mono">#${p.ticket}</span>
              </div>
              <span class="tag ${gCls}">${lang === "zh" ? p.action_zh : p.action_en}</span>
            </div>
            <div class="tk-meta-grid" style="margin-bottom:0;">
              <div class="tm-row"><span>${lang === "zh" ? "开仓 / 现价 / 浮盈" : "Entry / Current / PnL"}</span><strong>${p.entry_price} → ${p.current_price} (<span class="${p.unrealized_pnl_usd >= 0 ? "pos" : "neg"}">${fmtUSD(p.unrealized_pnl_usd, true)}</span>)</strong></div>
              <div class="tm-row"><span>${lang === "zh" ? "持仓健康度 / 1-ATR 波动" : "Health / 1-ATR Swing"}</span><strong>${p.health_score}/100 · <span class="${p.one_atr_pct >= 2.5 ? "neg" : "pos"}">${fmtUSD(p.one_atr_usd)} (${p.one_atr_pct}%)</span></strong></div>
              <div class="tm-row"><span>${lang === "zh" ? "当前 SL/TP · 周期共振" : "Current SL/TP · MTF"}</span><strong>${p.sl_price || "NONE"} / ${p.tp_price || "NONE"} · M5 ${p.m5_bias} / H1 ${p.h1_bias}</strong></div>
            </div>
            <div class="tk-levels" style="margin-bottom:0;">
              <div class="lv-box"><span class="lv-k">${lang === "zh" ? "建议止损 SL" : "Suggested SL"}</span><span class="lv-v neg">${p.suggested_sl}</span></div>
              <div class="lv-box"><span class="lv-k">${lang === "zh" ? "建议止盈 TP1" : "Suggested TP1"}</span><span class="lv-v accent">${p.suggested_tp1}</span></div>
              <div class="lv-box"><span class="lv-k">${lang === "zh" ? "建议止盈 TP2" : "Suggested TP2"}</span><span class="lv-v pos">${p.suggested_tp2}</span></div>
            </div>
            <ul class="pos-adv-reasons">${reasons.map((x) => `<li>${x}</li>`).join("")}</ul>
            <div style="display:flex;gap:8px;">
              <button class="btn btn-accent" style="flex:1;" onclick="window.__applyPosSltp(${p.ticket}, ${p.suggested_sl}, ${p.suggested_tp2})">${lang === "zh" ? "一键应用建议 SL/TP" : "Apply Suggested SL/TP"}</button>
              <button class="btn btn-subtle" onclick="window.__openInTerminal('${p.symbol}')">${lang === "zh" ? "看图" : "Chart"}</button>
              <button class="btn btn-kill" onclick="window.__closeMt5('${p.ticket}')">${T("btn_close")}</button>
            </div>
          </div>`;
      }).join("");
    }
  }

  window.__selectAiSym = (sym) => {
    aiSymbol = sym;
    loadAiAnalysis(sym, true);
  };

  window.__applyPosSltp = async (ticket, sl, tp) => {
    const r = await fetch(`/api/ai/positions/${encodeURIComponent(ticket)}/apply-sltp`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sl, tp }),
    });
    const d = await r.json();
    if (r.ok && d.ok) {
      showToast(`MT5 #${ticket} SL=${sl} / TP=${tp} updated`, "pos");
      await loadAiAnalysis(aiSymbol, true);
    } else {
      showToast(d.detail || d.error || "Modify SL/TP rejected (check MT5 Algo Trading)", "err");
    }
  };

  // ===== GLOBAL ACTIONS =====
  window.__toggleBlock = async (id, enabled) => {
    await fetch("/api/blocks/toggle", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ block_id: id, enabled }),
    });
    showToast(`${id.toUpperCase()} -> ${enabled ? "ON" : "OFF"}`, enabled ? "pos" : "warn");
  };

  window.__sniperExecute = async (sym, side) => {
    if (latestState?.header?.mode !== "live") {
      showToast(lang === "zh" ? "请先开启「实盘自动」确认后再执行真实订单" : "Arm Live Auto mode first to execute real MT5 orders", "warn");
      $("modal-live-confirm").classList.remove("hidden");
      return;
    }
    const r = await fetch("/api/trade/sniper-execute", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ symbol: sym, side, confirm_live: true }),
    });
    const d = await r.json();
    showToast(d.ok ? `Executed ${side.toUpperCase()} ${sym}` : `Guard Veto: ${d.error}`, d.ok ? "pos" : "err");
  };

  window.__closeMt5 = async (ticket) => {
    const r = await fetch(`/api/trade/close-mt5/${encodeURIComponent(ticket)}`, { method: "POST" });
    showToast(r.ok ? `Closed MT5 #${ticket}` : "Close rejected (check MT5 Algo Trading)", r.ok ? "pos" : "err");
  };

  window.__pinAlpha = async (alpha) => {
    await fetch("/api/alpha/pin", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ alpha_name: alpha }),
    });
    showToast(`Strategy -> ${alpha}`, "pos");
    if (!$("modal-alpha").classList.contains("hidden")) await runAlphaExploration();
    await refreshCandles(focusSymbol, periodOverride);
  };

  window.__applyTuned = async (sym) => {
    await fetch(`/api/tuning/apply/${encodeURIComponent(sym)}`, { method: "POST" });
    focusSymbol = sym;
    setView("terminal");
    await refreshCandles(sym, periodOverride);
    showToast(`Applied Walk-Forward profile: ${sym}`, "pos");
  };

  window.__openInTerminal = async (sym) => {
    setView("terminal");
    await switchFocusSymbol(sym);
  };

  function setView(v) {
    currentView = v;
    document.body.className = `view-${v}`;
    document.querySelectorAll("#main-nav .nav-item").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-view") === v);
    });
    requestAnimationFrame(() => {
      if (v === "ai") loadAiAnalysis(focusSymbol || aiSymbol || "USTECz", false);
      if (v === "blocks") drawConduits();
      if (v === "matrix" && latestState) renderMatrix(latestState);
      if (v === "terminal" && tvChart && $("tv-chart")) {
        const el = $("tv-chart");
        if (el.clientWidth > 20 && el.clientHeight > 40) {
          tvChart.applyOptions({ width: el.clientWidth, height: el.clientHeight });
        }
      }
    });
  }

  function bindControls() {
    document.querySelectorAll("[data-close]").forEach((b) => {
      b.addEventListener("click", () => $(b.getAttribute("data-close")).classList.add("hidden"));
    });
    document.querySelectorAll("#main-nav .nav-item").forEach((b) => {
      b.addEventListener("click", () => setView(b.getAttribute("data-view")));
    });
    document.querySelectorAll("#dock-tabs .dock-tab").forEach((b) => {
      b.addEventListener("click", () => {
        const key = b.getAttribute("data-dock");
        document.querySelectorAll("#dock-tabs .dock-tab").forEach((x) => x.classList.toggle("active", x === b));
        document.querySelectorAll(".dock-pane").forEach((p) => p.classList.toggle("active", p.id === `dock-pane-${key}`));
      });
    });

    $("btn-ai-refresh").addEventListener("click", () => loadAiAnalysis(aiSymbol || focusSymbol, true));
    $("btn-open-ai-full").addEventListener("click", () => setView("ai"));

    $("wl-filter").addEventListener("input", () => { if (latestState) renderWatchlist(latestState); });
    $("btn-lang-toggle").addEventListener("click", () => {
      lang = lang === "zh" ? "en" : "zh";
      localStorage.setItem("grok_lang", lang);
      applyLanguage();
      refreshCandles(focusSymbol, periodOverride);
    });

    document.querySelectorAll("#precision-pills .tf-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const prec = b.getAttribute("data-prec");
        periodOverride = prec;
        await fetch("/api/precision", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ precision: prec }) });
        await refreshCandles(focusSymbol, prec);
      });
    });

    document.querySelectorAll("#profile-pills .seg-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const prof = b.getAttribute("data-prof");
        await fetch("/api/control/profile", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ profile: prof }) });
        showToast(`Profile -> ${prof}`, "pos");
      });
    });

    $("btn-news-shield").addEventListener("click", async () => {
      const next = !(latestState?.news_shield?.enabled ?? true);
      await fetch("/api/control/news-shield", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ enabled: next }) });
    });

    $("btn-sniper-exec").addEventListener("click", () => {
      if (activeTicketData) window.__sniperExecute(activeTicketData.symbol, activeTicketData.side);
    });

    $("btn-mode-toggle").addEventListener("click", async () => {
      if (latestState?.header?.mode === "live") {
        await fetch("/api/control/mode", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ mode: "monitor", confirm_live: false }) });
        showToast("Switched to Monitor Mode", "warn");
      } else {
        $("modal-live-confirm").classList.remove("hidden");
      }
    });

    $("btn-confirm-live-go").addEventListener("click", async () => {
      await fetch("/api/control/mode", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ mode: "live", confirm_live: true }) });
      $("modal-live-confirm").classList.add("hidden");
      showToast("LIVE MT5 Auto-Trade Armed", "pos");
    });

    $("btn-kill").addEventListener("click", async () => {
      const next = !(latestState?.header?.kill_switch);
      await fetch("/api/control/kill-switch", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ enabled: next, close_all_mt5: false }) });
      showToast(next ? "KILL SWITCH ENGAGED" : "Kill Switch Released", next ? "err" : "pos");
    });

    $("btn-pairs").addEventListener("click", openPairsModal);
    $("btn-pairs-inline").addEventListener("click", openPairsModal);
    $("pairs-search-input").addEventListener("input", renderPairsModal);
    $("btn-pairs-check-all").addEventListener("click", () => { (symbolsCatalogCache?.open_charts || []).forEach((c) => modalSelectedSet.add(c.symbol)); renderPairsModal(); });
    $("btn-pairs-clear").addEventListener("click", () => { modalSelectedSet.clear(); renderPairsModal(); });
    $("btn-apply-pairs").addEventListener("click", async () => {
      const syms = Array.from(modalSelectedSet);
      if (!syms.length) return;
      await fetch("/api/symbols/select", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ symbols: syms, focus_symbol: syms[0], run_backtest: true }) });
      $("modal-pairs").classList.add("hidden");
      focusSymbol = syms[0];
      await refreshCandles(focusSymbol, periodOverride);
    });
    const syncCharts = async (pf) => {
      await fetch("/api/symbols/sync-open-charts", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ period_filter: pf }) });
      $("modal-pairs").classList.add("hidden");
    };
    $("btn-sync-all-open").addEventListener("click", () => syncCharts("ALL"));
    $("btn-sync-m5-open").addEventListener("click", () => syncCharts("M5"));
    $("btn-sync-h1-open").addEventListener("click", () => syncCharts("H1"));

    $("btn-alpha-lab").addEventListener("click", openAlphaLabModal);
    $("btn-run-alpha-explore").addEventListener("click", runAlphaExploration);
    $("btn-alpha-auto").addEventListener("click", () => window.__pinAlpha("AUTO"));
    document.querySelectorAll("#alpha-lab-prec-pills .tf-btn").forEach((b) => {
      b.addEventListener("click", () => {
        alphaLabPeriod = b.getAttribute("data-aprec");
        document.querySelectorAll("#alpha-lab-prec-pills .tf-btn").forEach((x) => x.classList.toggle("active", x === b));
        runAlphaExploration();
      });
    });

    $("btn-arena-auto").addEventListener("click", () => window.__pinAlpha("AUTO"));
    $("btn-arena-refresh").addEventListener("click", async () => {
      showToast("Running 6-Family VectorBT Backtest...", "pos");
      await fetch("/api/backtest/run", { method: "POST" });
    });
    $("btn-backtest").addEventListener("click", async () => {
      const btn = $("btn-backtest");
      btn.textContent = T("btn_backtest_run");
      try { await fetch("/api/backtest/run", { method: "POST" }); } finally { btn.textContent = T("btn_backtest"); }
    });
    $("btn-pipeline").addEventListener("click", openPipelineModal);
    $("btn-quantstats").addEventListener("click", () => {
      $("quantstats-iframe").src = `/api/quantstats/report?t=${Date.now()}`;
      $("modal-quantstats").classList.remove("hidden");
    });

    window.addEventListener("resize", () => { if (currentView === "blocks") requestAnimationFrame(drawConduits); });
  }

  function connectWS() {
    const proto = location.protocol === "https:" ? "wss" : "ws";
    const ws = new WebSocket(`${proto}://${location.host}/ws/live`);
    ws.onmessage = (ev) => { try { applyState(JSON.parse(ev.data)); } catch (_) {} };
    ws.onclose = () => setTimeout(connectWS, 2000);
    ws.onerror = () => ws.close();
  }

  window.addEventListener("DOMContentLoaded", async () => {
    initChart();
    bindControls();
    applyLanguage();
    animateTorus();
    try {
      const r = await fetch("/api/state");
      if (r.ok) {
        const st = await r.json();
        focusSymbol = st.header?.focus_symbol || "";
        applyState(st);
      }
    } catch (e) {
      console.error("Init error", e);
    }
    if (focusSymbol) await refreshCandles(focusSymbol, periodOverride);
    connectWS();
  });
})();
