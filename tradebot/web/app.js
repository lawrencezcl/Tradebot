(() => {
  "use strict";

  // ===== BILINGUAL I18N DICTIONARY (中文 / EN) =====
  const I18N = {
    zh: {
      brand_sub: "AI 量化交易系统",
      brand_tag: "纯 MT5 MCP · 5/15/30s 逐笔",
      btn_alpha_lab: "指标实验室",
      modal_alpha_title: "高胜率指标实验室 — 5s/15s/30s 逐笔 & 多周期 6 家族胜率竞技场",
      btn_run_explore: "🔬 运行实证探索",
      btn_exploring: "探索回测中...",
      btn_alpha_auto: "自动优选冠军",
      btn_pin_alpha: "采用此策略",
      regime_trend: "趋势延续",
      regime_range: "震荡回归",
      cot_badge: "🧠 AI 实时决策推理",
      nav_warroom: "⚡ 战情总控 · WAR ROOM",
      nav_matrix: "🔬 深度量化矩阵 · QUANT MATRIX",
      nav_arena: "🏆 策略竞技场 · ALPHA ARENA",
      tb_canvas_title: "VISUAL TRADING BLOCK OS · 交互式实时量化节点流水线 (点击节点开关可实时启停模块)",
      sniper_title: "🎯 主力实盘狙击雷达 · A+ 交易计划与分批止盈标尺",
      sniper_sub: "多周期共振 · 1/4凯利精准手数 · TP1 (+1R 50%锁盈+保本) → TP2 趋势追踪",
      arena_title: "🏆 ALPHA ARENA · 6大高胜率策略引擎实盘排行榜 (NOF1 风格竞技场)",
      arena_tuned_title: "🎯 三大主力品种 Walk-Forward 专项调优参数包 (XAUUSDz / USTECz / BTCUSDz)",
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
      kpi_prob: "模型胜率",
      kpi_cycle: "周期",
      btn_backtest: "策略回测",
      btn_backtest_run: "回测中...",
      btn_quantstats: "绩效报告",
      btn_pipeline: "10模块",
      btn_kill: "急停",
      btn_kill_active: "已急停",
      btn_pairs: (n) => `交易对 (${n})`,
      btn_mode_monitor: "实盘自动: 关 (监控)",
      btn_mode_live: "实盘自动: 开 (LIVE)",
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
      avg_corr_lbl: (v) => `平均相关 |ρ| ${v}`,
      panel_microfish: "群体智能体",
      sub_microfish: "六路智能体投票 · MT5 实时行情 · SuperTrend + 筹码峰",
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
      algo_on: "算法交易开",
      algo_locked: "算法锁安全",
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
    },
    en: {
      brand_sub: "TRADING SYSTEM",
      brand_tag: "100% MT5 MCP · 5/15/30s TICK",
      btn_alpha_lab: "ALPHA LAB",
      modal_alpha_title: "HIGH-WIN-RATE ALPHA LAB — 5s/15s/30s TICK & MTF 6-FAMILY ARENA",
      btn_run_explore: "🔬 Run Exploration",
      btn_exploring: "EXPLORING...",
      btn_alpha_auto: "Auto Champion",
      btn_pin_alpha: "Pin Alpha",
      regime_trend: "TRENDING",
      regime_range: "RANGING",
      cot_badge: "🧠 AI DECISION RATIONALE",
      nav_warroom: "⚡ WAR ROOM · COMMAND",
      nav_matrix: "🔬 QUANT MATRIX · 12 PANELS",
      nav_arena: "🏆 ALPHA ARENA · LEADERBOARD",
      tb_canvas_title: "VISUAL TRADING BLOCK OS · INTERACTIVE LIVE QUANT NODE PIPELINE (TOGGLE MODULES LIVE)",
      sniper_title: "🎯 LIVE SNIPER RADAR · A+ TRADE PLANS & PARTIAL-TP RULER",
      sniper_sub: "MTF CONFLUENCE · 1/4 KELLY LOTS · TP1 (+1R 50% PARTIAL + BE) → TP2 RUNNER",
      arena_title: "🏆 ALPHA ARENA · 6-ENGINE HEAD-TO-HEAD STRATEGY LEADERBOARD (NOF1 STYLE)",
      arena_tuned_title: "🎯 WALK-FORWARD TUNED CHAMPION PROFILES (XAUUSDz / USTECz / BTCUSDz)",
      panel_compound: "COMPOUNDING ENGINE",
      sub_compound: "MILESTONE LADDER · +1R BE · ATR TRAIL · KILLZONE & NEWS SHIELD",
      prof_monk: "MONK SAFE",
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
      btn_quantstats: "QUANTSTATS",
      btn_pipeline: "10-MODULES",
      btn_kill: "KILL",
      btn_kill_active: "KILL: ON",
      btn_pairs: (n) => `PAIRS (${n})`,
      btn_mode_monitor: "AUTO TRADE: OFF",
      btn_mode_live: "AUTO TRADE: LIVE",
      btn_lang: "中文 / EN",
      live_feed: "LIVE FEED",
      panel_wallet: "WALLET",
      wallet_hero_lbl: "MT5 REAL EQUITY / FLOATING PNL",
      sub_mt5_bal: "BALANCE",
      sub_mt5_free: "FREE MARGIN",
      sub_mt5_hist: "MT5 HIST",
      outcome_matrix_lbl: "OUTCOME MATRIX (6×6)",
      win_lbl: (v) => `WIN ${v}%`,
      panel_entanglement: "ENTANGLEMENT MAP",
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

  function playHudChime(freq = 660, duration = 0.07, type = "sine") {
    if (!sfxEnabled) return;
    try {
      if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(freq * 1.28, audioCtx.currentTime + duration);
      gain.gain.setValueAtTime(0.045, audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start();
      osc.stop(audioCtx.currentTime + duration);
    } catch (_) {}
  }

  // ===== FULL-VIEWPORT 3D CYBER-GRID & STARFIELD BACKGROUND =====
  const bgParticles = Array.from({ length: 58 }, () => ({
    x: Math.random(),
    y: Math.random(),
    vx: (Math.random() - 0.5) * 0.00028,
    vy: (Math.random() - 0.5) * 0.00022,
    r: 0.9 + Math.random() * 1.7,
    hue: Math.random() > 0.45 ? "0,240,255" : Math.random() > 0.5 ? "168,85,247" : "16,229,155",
  }));

  function animateCyberBackground() {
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

      // Perspective 3D cyber floor grid
      const horizonY = h * 0.58;
      ctx.strokeStyle = "rgba(0, 240, 255, 0.055)";
      ctx.lineWidth = 1;
      for (let i = -10; i <= 10; i++) {
        ctx.beginPath();
        ctx.moveTo(w * 0.5 + i * 48, horizonY);
        ctx.lineTo(w * 0.5 + i * 240, h);
        ctx.stroke();
      }
      const scrollOff = (torusAngle * 18) % 36;
      for (let y = horizonY; y < h; y += 34) {
        const py = y + scrollOff * ((y - horizonY) / (h - horizonY + 1));
        if (py > h) continue;
        ctx.beginPath();
        ctx.moveTo(0, py);
        ctx.lineTo(w, py);
        ctx.stroke();
      }

      // Floating neural quant particles + proximity constellation lines
      bgParticles.forEach((p) => {
        p.x = (p.x + p.vx + 1) % 1;
        p.y = (p.y + p.vy + 1) % 1;
        const px = p.x * w;
        const py = p.y * h;
        ctx.beginPath();
        ctx.arc(px, py, p.r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(${p.hue}, 0.52)`;
        ctx.fill();
      });

      for (let i = 0; i < bgParticles.length; i++) {
        for (let j = i + 1; j < bgParticles.length; j++) {
          const dx = (bgParticles[i].x - bgParticles[j].x) * w;
          const dy = (bgParticles[i].y - bgParticles[j].y) * h;
          const d2 = dx * dx + dy * dy;
          if (d2 < 14000) {
            ctx.beginPath();
            ctx.moveTo(bgParticles[i].x * w, bgParticles[i].y * h);
            ctx.lineTo(bgParticles[j].x * w, bgParticles[j].y * h);
            ctx.strokeStyle = `rgba(0, 240, 255, ${(1 - d2 / 14000) * 0.10})`;
            ctx.stroke();
          }
        }
      }
    }
    requestAnimationFrame(animateCyberBackground);
  }

  // ===== TRADING BLOCKS + AI RATIONALE + SMALL-ACCOUNT COMPOUNDING =====
  function renderTradingBlocks(blocks, rationale) {
    if (blocks && blocks.length) {
      $("trading-blocks-row").innerHTML = blocks
        .map((b) => {
          const title = lang === "zh" ? b.title_zh : b.title_en;
          const toggleHtml = b.toggleable
            ? `<button class="tb-toggle ${b.enabled ? "" : "off"}" onclick="window.__toggleBlock('${b.id}', ${!b.enabled})">${b.enabled ? "ON" : "OFF"}</button>`
            : "";
          return `
            <div class="tblock ${b.status}" data-bid="${b.id}">
              <span class="tb-port in"></span>
              <span class="tb-port out"></span>
              <div class="tb-top">
                <span>${b.step} · ${title}</span>
                <div class="tb-top-right">
                  ${toggleHtml}
                  <span class="tb-state ${b.status}">${b.status}</span>
                </div>
              </div>
              <div class="tb-val" title="${b.val}">${b.val}</div>
              <div class="tb-sub" title="${b.sub}">${b.sub}</div>
            </div>`;
        })
        .join("");
      requestAnimationFrame(drawTradingBlockConduits);
    }
    if (rationale) {
      $("ai-cot-text").textContent = lang === "zh" ? rationale.zh : rationale.en;
    }
  }

  function drawTradingBlockConduits() {
    const canvas = $("tb-node-canvas");
    const svg = $("tb-conduits-svg");
    if (!canvas || !svg) return;
    const nodes = Array.from(canvas.querySelectorAll(".tblock"));
    if (nodes.length < 2) return;
    const cRect = canvas.getBoundingClientRect();
    if (cRect.width < 40 || cRect.height < 40) return;

    svg.setAttribute("viewBox", `0 0 ${cRect.width} ${cRect.height}`);
    let defs = `<defs>
      <filter id="tbGlow" x="-30%" y="-30%" width="160%" height="160%">
        <feGaussianBlur stdDeviation="2.4" result="blur" />
        <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
      </filter>
    </defs>`;
    let pathsHtml = "";

    for (let i = 0; i < nodes.length - 1; i++) {
      const a = nodes[i].getBoundingClientRect();
      const b = nodes[i + 1].getBoundingClientRect();
      const ax = a.right - cRect.left;
      const ay = a.top + a.height / 2 - cRect.top;
      const bx = b.left - cRect.left;
      const by = b.top + b.height / 2 - cRect.top;

      let d = "";
      if (Math.abs(ay - by) < 25) {
        // Horizontal connection in same row
        const mx = (ax + bx) / 2;
        d = `M ${ax.toFixed(1)} ${ay.toFixed(1)} C ${mx.toFixed(1)} ${ay.toFixed(1)}, ${mx.toFixed(1)} ${by.toFixed(1)}, ${bx.toFixed(1)} ${by.toFixed(1)}`;
      } else {
        // Sleek glowing S-curve from Row 1 Node 3 right-port down to Row 2 Node 4 left-port
        const midY = (ay + by) / 2;
        const padX = 14;
        d = `M ${ax.toFixed(1)} ${ay.toFixed(1)} C ${(ax + padX).toFixed(1)} ${ay.toFixed(1)}, ${(ax + padX).toFixed(1)} ${midY.toFixed(1)}, ${(cRect.width / 2).toFixed(1)} ${midY.toFixed(1)} S ${(bx - padX).toFixed(1)} ${by.toFixed(1)}, ${bx.toFixed(1)} ${by.toFixed(1)}`;
      }

      const isVeto = nodes[i].classList.contains("VETO") || nodes[i + 1].classList.contains("VETO");
      const isAct = nodes[i].classList.contains("ACTIVE") && nodes[i + 1].classList.contains("ACTIVE");
      const stroke = isVeto ? "#ff3b5c" : isAct ? "#10e59b" : "#00f0ff";
      const dur = isVeto ? "2.6s" : (Math.abs(ay - by) < 25 ? "1.35s" : "2.1s");

      pathsHtml += `
        <path d="${d}" fill="none" stroke="${stroke}" stroke-opacity="0.22" stroke-width="5" filter="url(#tbGlow)" />
        <path d="${d}" fill="none" stroke="${stroke}" stroke-opacity="0.72" stroke-width="1.6" stroke-dasharray="5 4" />
        <circle r="3.4" fill="#ffffff" stroke="${stroke}" stroke-width="1.5" filter="url(#tbGlow)">
          <animateMotion dur="${dur}" repeatCount="indefinite" path="${d}" />
        </circle>`;
    }
    svg.innerHTML = defs + pathsHtml;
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

  function renderSniperCards(cards) {
    const grid = $("sniper-cards-grid");
    if (!grid || !cards || !cards.length) return;
    const top3 = cards.slice(0, 3);
    const chartLbl = lang === "zh" ? "📈 看图" : "📈 Chart";
    const execLbl = lang === "zh" ? "⚡ 一键风控开仓" : "⚡ Sniper Exec";
    const mtfLbl = lang === "zh" ? "多周期共振" : "MTF";

    grid.innerHTML = top3
      .map((c) => {
        const isBuy = c.side === "buy";
        const gCls = c.grade.includes("A+") ? "aplus" : c.grade.startsWith("A ") ? "asetup" : "watch";
        const cardCls = c.grade.includes("A+") ? "grade-aplus" : "";
        const dirTxt = isBuy ? (lang === "zh" ? "做多 LONG ▲" : "LONG ▲") : (lang === "zh" ? "做空 SHORT ▼" : "SHORT ▼");
        const mtf = c.mtf || { htf: "UP", m5: "UP", ltf: "UP", aligned: 2 };
        return `
          <div class="sniper-card ${cardCls}">
            <div class="sc-top">
              <span class="sc-sym">${c.tuned ? "★ " : ""}${c.symbol} <span class="dim" style="font-size:10px;">${c.period} · ${c.asset_class}</span></span>
              <span class="sc-grade ${gCls}">${c.grade} · ${c.score}</span>
            </div>
            <div class="sc-price-row">
              <span class="sc-price">${fmtPrice(c.entry_price, c.digits)}</span>
              <span class="sc-dir ${c.side}">${dirTxt}</span>
            </div>
            <div class="sc-mtf-row">
              <div class="mtf-leds">
                <span class="dim">${mtfLbl} (${mtf.aligned}/3):</span>
                <span class="mtf-led"><span class="led-dot ${mtf.htf === "UP" ? "up" : "dn"}"></span>HTF</span>
                <span class="mtf-led"><span class="led-dot ${mtf.m5 === "UP" ? "up" : "dn"}"></span>M5</span>
                <span class="mtf-led"><span class="led-dot ${mtf.ltf === "UP" ? "up" : "dn"}"></span>LTF</span>
              </div>
              <span class="emerald" style="font-weight:800;">OOS ${c.win_rate_pct}% · PF ${c.profit_factor}</span>
            </div>
            <div class="sc-ruler-wrap">
              <div class="sc-ruler-bar">
                <div class="sc-seg-sl"></div>
                <div class="sc-seg-tp1"></div>
                <div class="sc-seg-tp2"></div>
              </div>
              <div class="sc-ruler-labels">
                <div class="sc-rl-box">
                  <span class="sc-rl-lbl">SL (-${fmtUSD(c.risk_usd)})</span>
                  <span class="sc-rl-val coral">${fmtPrice(c.sl_price, c.digits)}</span>
                </div>
                <div class="sc-rl-box">
                  <span class="sc-rl-lbl">TP1 +${c.be_trigger_r}R 50%+BE</span>
                  <span class="sc-rl-val cyan">${fmtPrice(c.tp1_price, c.digits)}</span>
                </div>
                <div class="sc-rl-box">
                  <span class="sc-rl-lbl">TP2 (+${fmtUSD(c.tp2_usd)})</span>
                  <span class="sc-rl-val emerald">${fmtPrice(c.tp2_price, c.digits)}</span>
                </div>
              </div>
            </div>
            <div class="sc-foot">
              <span class="sc-kelly">1/4 Kelly <strong class="cyan">${c.lot_size} lot</strong> · R:R <strong class="emerald">1:${c.rr_ratio}</strong> · ${c.alpha_name.split("_")[0]}</span>
              <div class="sc-btns">
                <button class="mini-btn" onclick="window.__focusFromSniper('${c.symbol}')">${chartLbl}</button>
                <button class="mini-btn cyan-btn" onclick="window.__sniperExecute('${c.symbol}', '${c.side}')">${execLbl}</button>
              </div>
            </div>
          </div>`;
      })
      .join("");
  }

  window.__focusFromSniper = async (sym) => {
    playHudChime(680, 0.06);
    await switchFocusSymbol(sym);
    const chartEl = $("tv-chart");
    if (chartEl) chartEl.scrollIntoView({ behavior: "smooth", block: "center" });
    showToast(lang === "zh" ? `图表已聚焦至 ${sym} 专项调优视图` : `Focused chart on ${sym}`, "info");
  };

  function renderAlphaArena(arena, tuned) {
    const lbWrap = $("arena-leaderboard-wrap");
    if (lbWrap && arena && arena.length) {
      const pinLbl = T("btn_pin_alpha");
      lbWrap.innerHTML = `
        <table class="alpha-table">
          <thead>
            <tr>
              <th>#</th>
              <th>${lang === "zh" ? "策略引擎 (ALPHA ENGINE)" : "ALPHA ENGINE"}</th>
              <th>${lang === "zh" ? "平均胜率" : "AVG WIN RATE"}</th>
              <th>${lang === "zh" ? "样本外 OOS 胜率" : "OOS WIN RATE"}</th>
              <th>${lang === "zh" ? "平均盈亏比 PF" : "AVG PF"}</th>
              <th>${lang === "zh" ? "平均净收益" : "AVG RETURN"}</th>
              <th>${lang === "zh" ? "平均最大回撤" : "AVG MAX DD"}</th>
              <th>${lang === "zh" ? "夺冠品种数" : "CROWNS"}</th>
              <th>${lang === "zh" ? "操作" : "ACTION"}</th>
            </tr>
          </thead>
          <tbody>
            ${arena
              .map((r, i) => {
                const isBase = r.alpha_name === "Baseline_EMA_RSI";
                const cls = i === 0 ? "champ-row" : isBase ? "base-row" : "";
                return `
                  <tr class="${cls}">
                    <td><strong>${i === 0 ? "👑 1" : i + 1}</strong></td>
                    <td><strong>${r.alpha_name}</strong> ${r.is_pinned ? '<span class="tuned-badge">PINNED</span>' : ""}</td>
                    <td>
                      <span class="arena-bar-bg"><span class="arena-bar-fill" style="width:${Math.min(100, r.avg_win_rate)}%"></span></span>
                      <strong class="${r.avg_win_rate >= 55 ? "emerald" : "amber"}">${r.avg_win_rate}%</strong>
                    </td>
                    <td class="${r.avg_oos_wr >= 55 ? "emerald" : "amber"}"><strong>${r.avg_oos_wr}%</strong></td>
                    <td class="cyan"><strong>${r.avg_pf}</strong></td>
                    <td class="${r.avg_return_pct >= 0 ? "emerald" : "coral"}">${r.avg_return_pct >= 0 ? "+" : ""}${r.avg_return_pct}%</td>
                    <td class="coral">-${r.avg_max_dd}%</td>
                    <td><strong class="amber">${r.champion_count} / ${r.symbols_tested}</strong></td>
                    <td><button class="mini-btn cyan-btn" onclick="window.__pinAlpha('${r.alpha_name}')">${pinLbl}</button></td>
                  </tr>`;
              })
              .join("")}
          </tbody>
        </table>`;
    }

    const tWrap = $("arena-tuned-cards");
    if (tWrap && tuned && tuned.length) {
      const applyTxt = lang === "zh" ? "应用并切换" : "Apply & Focus";
      const activeTxt = lang === "zh" ? "当前焦点" : "FOCUSED";
      tWrap.innerHTML = tuned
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
        .join("");
    }
  }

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

    // Update SVG Wealth Ascension Ring + Top War-Room Streak/Daily pills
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

    const stPill = $("nav-streak-pill");
    if (stPill) {
      const ws = Number(comp.win_streak || 0);
      const sm = Number(comp.streak_mult || 1.0).toFixed(2);
      stPill.textContent =
        lang === "zh"
          ? `⚡ 反马丁连胜 ${ws} · ${sm}x 乘数`
          : `⚡ ANTI-MARTINGALE STREAK ${ws} · ${sm}x`;
    }
    const dyPill = $("nav-daily-pill");
    if (dyPill) {
      const dp = Number(comp.daily_pnl_usd || 0);
      const tgt = Number(comp.daily_profit_target_pct || 4.0);
      dyPill.textContent =
        lang === "zh"
          ? `日浮盈 ${fmtUSD(dp, true)} / 锁盈目标 +${tgt}%`
          : `DAILY ${fmtUSD(dp, true)} / LOCK +${tgt}%`;
    }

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
      sb.className = `prof-pill ${shield.enabled ? "shield-on" : "shield-off"}`;
      const sc = $("shield-status-chip");
      sc.textContent = lang === "zh" ? shield.reason_zh.split("·")[0].trim() : shield.severity;
      sc.className = `sess-chip ${shield.blocked ? "shield-block" : "shield-clear"}`;
    }

    // Draw 30-trade geometric compounding projection fan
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

      // Filled gradient band between conservative and optimistic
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
      grad.addColorStop(0, "rgba(16, 229, 155, 0.25)");
      grad.addColorStop(1, "rgba(0, 240, 255, 0.04)");
      ctx.fillStyle = grad;
      ctx.fill();

      [
        { arr: cons, color: "rgba(148, 163, 184, 0.65)", lw: 1.1 },
        { arr: base, color: "#00f0ff", lw: 2.0 },
        { arr: opt, color: "#10e59b", lw: 1.5 },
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

      // Target milestone horizontal dashed line if inside chart bounds
      const nextM = Number(comp.next_milestone_usd || 0);
      if (nextM > minV && nextM < maxV) {
        const ym = mapY(nextM);
        ctx.setLineDash([3, 3]);
        ctx.strokeStyle = "rgba(255, 176, 32, 0.65)";
        ctx.beginPath();
        ctx.moveTo(4, ym);
        ctx.lineTo(w - 4, ym);
        ctx.stroke();
        ctx.setLineDash([]);
      }
    }
  }

  let tvChart = null;
  let candleSeries = null;
  let kalmanSeries = null;
  let vwapSeries = null;
  let kamaSeries = null;
  let stPriceLine = null;
  let chipPriceLine = null;
  let lastCandleFetch = 0;
  let alphaLabPeriod = "S30";

  const $ = (id) => document.getElementById(id);

  function fmtUSD(v, showSign = false) {
    const n = Number(v || 0);
    const sign = showSign ? (n >= 0 ? "+" : "-") : (n < 0 ? "-" : "");
    return `${sign}$${Math.abs(n).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  }

  function fmtPrice(v, digits = 2) {
    const n = Number(v || 0);
    return n.toLocaleString("en-US", {
      minimumFractionDigits: Math.min(5, Math.max(2, digits)),
      maximumFractionDigits: Math.min(5, Math.max(2, digits)),
    });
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
    if (symbolsCatalogCache && !$("modal-pairs").classList.contains("hidden")) {
      renderPairsModal();
    }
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

  // ===== TRADINGVIEW LIGHTWEIGHT CHARTS (MODULE 01) =====
  function initLightweightChart() {
    const container = $("tv-chart");
    if (!container || typeof LightweightCharts === "undefined") return;
    tvChart = LightweightCharts.createChart(container, {
      layout: {
        background: { type: "solid", color: "#060a13" },
        textColor: "#8aa0c2",
        fontSize: 10,
      },
      grid: {
        vertLines: { color: "rgba(23, 35, 56, 0.55)" },
        horzLines: { color: "rgba(23, 35, 56, 0.55)" },
      },
      crosshair: { mode: LightweightCharts.CrosshairMode.Normal },
      rightPriceScale: { borderColor: "#172338" },
      timeScale: { borderColor: "#172338", timeVisible: true, secondsVisible: false, rightOffset: 10 },
      width: container.clientWidth || 460,
      height: 182,
    });

    candleSeries = tvChart.addCandlestickSeries({
      upColor: "#00f0ff",
      downColor: "#ff3b5c",
      borderUpColor: "#00f0ff",
      borderDownColor: "#ff3b5c",
      wickUpColor: "#00f0ff",
      wickDownColor: "#ff3b5c",
    });

    kalmanSeries = tvChart.addLineSeries({ color: "#00f0ff", lineWidth: 1.8, priceLineVisible: false, lastValueVisible: false });
    vwapSeries = tvChart.addLineSeries({ color: "#ffb020", lineWidth: 1.3, lineStyle: 2, priceLineVisible: false, lastValueVisible: false });
    kamaSeries = tvChart.addLineSeries({ color: "#a855f7", lineWidth: 1.3, priceLineVisible: false, lastValueVisible: false });

    const ro = new ResizeObserver(() => {
      if (tvChart && container.clientWidth > 20) {
        tvChart.applyOptions({ width: container.clientWidth });
      }
    });
    ro.observe(container);
  }

  async function refreshCandles(sym = focusSymbol, per = periodOverride) {
    if (!sym) return;
    try {
      const qPer = per && per !== "AUTO" ? `&period=${encodeURIComponent(per)}` : "";
      const resp = await fetch(`/api/candles/${encodeURIComponent(sym)}?limit=180${qPer}`);
      if (!resp.ok) return;
      const data = await resp.json();
      const extra = [];
      if (data.supertrend_level) extra.push(`SuperTrend ${fmtPrice(data.supertrend_level, data.digits)}`);
      if (data.chip_peak_level) extra.push(`${lang === "zh" ? "筹码峰" : "ChipPeak"} ${fmtPrice(data.chip_peak_level, data.digits)}`);
      $("quant-subtitle").textContent = `${data.symbol} · ${data.period} · MT5 MCP${extra.length ? " · " + extra.join(" · ") : ""}`;

      if (candleSeries && data.candles && data.candles.length) {
        const prec = Math.min(5, Math.max(2, Number(data.digits || 2)));
        tvChart.applyOptions({
          timeScale: { borderColor: "#172338", timeVisible: true, secondsVisible: Boolean(data.is_subminute), rightOffset: 10 },
        });
        candleSeries.applyOptions({
          priceFormat: { type: "price", precision: prec, minMove: Number((1 / Math.pow(10, prec)).toFixed(prec)) },
        });
        candleSeries.setData(data.candles);
        kalmanSeries.setData(data.kalman || []);
        vwapSeries.setData(data.vwap || []);
        kamaSeries.setData(data.kama || []);
        // Compact & deduplicate markers per timestamp to prevent label stacking on candles
        const rawMarkers = Array.isArray(data.markers) ? data.markers : [];
        const byTime = new Map();
        rawMarkers.forEach((mk) => {
          const isBuy = String(mk.text || "").toUpperCase().startsWith("BUY") || mk.shape === "arrowUp";
          byTime.set(mk.time, {
            ...mk,
            text: isBuy ? "B" : "S",
            size: 1,
          });
        });
        const cleanMarkers = Array.from(byTime.values())
          .sort((a, b) => Number(a.time) - Number(b.time))
          .slice(-6);
        candleSeries.setMarkers(cleanMarkers);

        // Update live Microstructure HUD strip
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

        // Update MT5 SuperTrend & 筹码峰 reference price lines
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
            color: "#10e59b",
            lineWidth: 1,
            lineStyle: 2,
            axisLabelVisible: true,
            title: "ST",
          });
        }
        if (data.chip_peak_level) {
          chipPriceLine = candleSeries.createPriceLine({
            price: Number(data.chip_peak_level),
            color: "#ffb020",
            lineWidth: 1,
            lineStyle: 1,
            axisLabelVisible: true,
            title: "POC",
          });
        }
        tvChart.timeScale().fitContent();
        tvChart.timeScale().scrollToPosition(10, false);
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
      ctx.fillStyle = b.pct > 70 ? "rgba(0, 240, 255, 0.65)" : "rgba(168, 85, 247, 0.48)";
      ctx.fillRect(w - bw - 2, y + 1, bw, Math.max(2, rowH - 2));
    });
  }

  // ===== RENDER SYMBOL TABS BAR =====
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
  }

  // ===== PANEL 1: WALLET (100% REAL MT5 ACCOUNT) =====
  function renderWallet(wallet) {
    if (!wallet) return;
    $("wallet-mode-tag").textContent = `MT5 · ${wallet.mode}`;
    $("wallet-mt5-eq").textContent = fmtUSD(wallet.mt5_equity);
    const pnlEl = $("wallet-mt5-pnl");
    const fpnl = Number(wallet.mt5_floating_pnl || 0);
    pnlEl.textContent = fmtUSD(fpnl, true);
    pnlEl.className = `hero-pnl ${fpnl >= 0 ? "emerald" : "coral"}`;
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
        ctx.strokeStyle = "#00f0ff";
        ctx.lineWidth = 1.6;
        ctx.stroke();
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
          ctx.fillStyle = v >= 0 ? "rgba(0, 240, 255, 0.78)" : "rgba(255, 59, 92, 0.78)";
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
      const radius = Math.min(w, h) * 0.36;

      [0.35, 0.68, 1.0].forEach((f) => {
        ctx.beginPath();
        ctx.arc(cx, cy, radius * f, 0, Math.PI * 2);
        ctx.strokeStyle = "rgba(0, 240, 255, 0.14)";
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
          ? `rgba(0, 240, 255, ${0.14 + strength * 0.65})`
          : `rgba(255, 59, 92, ${0.18 + strength * 0.65})`;
        ctx.lineWidth = 0.7 + strength * 1.4;
        ctx.stroke();
      });

      nodes.forEach((n) => {
        const p = posMap[n.id];
        ctx.beginPath();
        ctx.arc(p.x, p.y, 4.2, 0, Math.PI * 2);
        ctx.fillStyle = n.last_ret_pct >= 0 ? "#00f0ff" : "#ff3b5c";
        ctx.fill();
        ctx.font = "700 8.5px monospace";
        ctx.fillStyle = "#dbe7ff";
        const lx = cx + Math.cos(n.angle) * (radius + 17);
        const ly = cy + Math.sin(n.angle) * (radius + 13);
        ctx.textAlign = "center";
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
        ctx.fillStyle = i % 5 === 0 ? "#ff3b5c" : "rgba(0, 240, 255, 0.55)";
        ctx.fillRect((i / count) * w, (h - bh) / 2, 2, bh);
      }
    }
  }

  // ===== PANEL 3: MICROFISH =====
  function renderMicrofish(mf) {
    if (!mf) return;
    const dir = mf.consensus_direction || "UP";
    const sym = mf.symbol || focusSymbol || "MT5";
    $("microfish-consensus").textContent = `${sym} · ${dir} (${Number(mf.consensus_score || 50).toFixed(0)})`;
    $("torus-tag").textContent = `${sym} · 4,896 · ${dir}`;

    const agents = mf.agents || {};
    const names = ["TAPE", "FLOW", "BOOK", "MM", "ARB", "MACRO"];
    const trackLabels = T("track_names");
    const colors = {
      TAPE: "#00f0ff",
      FLOW: "#10e59b",
      BOOK: "#a855f7",
      MM: "#ffb020",
      ARB: "#38bdf8",
      MACRO: "#ff3b5c",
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
      ctx.strokeStyle = "rgba(255,255,255,0.1)";
      ctx.beginPath();
      ctx.moveTo(0, h / 2);
      ctx.lineTo(w, h / 2);
      ctx.stroke();

      const pts = wave.length >= 2 ? wave : [0, 0.5, -0.3, 1.1, 0.8, 1.4];
      const maxAbs = Math.max(3, ...pts.map((x) => Math.abs(x)));
      [
        { color: "#00f0ff", mult: 1.0 },
        { color: "#a855f7", mult: -0.65 },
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
          const color = ratio < 0.35 ? "#00f0ff" : ratio < 0.7 ? "#a855f7" : "#ff4d94";
          ctx.fillStyle = color;
          ctx.fillRect(2 + i * bw, h - bh, Math.max(2, bw - 2), bh);
        });
      }
    }
  }

  function animateTorus() {
    torusAngle += 0.012;
    const tr = setupHiDPI($("canvas-torus"));
    if (tr) {
      const { ctx, w, h } = tr;
      ctx.clearRect(0, 0, w, h);
      const cx = w * 0.48;
      const cy = h * 0.5;
      const R = Math.min(w, h) * 0.27;
      const r = Math.min(w, h) * 0.135;

      const mf = latestState?.microfish || {};
      const score = Number(mf.consensus_score || 55);
      const isUp = (mf.consensus_direction || "UP") === "UP";

      // Holographic orbital rings around the 3D Torus
      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      ctx.beginPath();
      ctx.ellipse(cx, cy, R * 1.48, R * 0.52, torusAngle * 0.35, 0, Math.PI * 2);
      ctx.strokeStyle = "rgba(0, 240, 255, 0.16)";
      ctx.lineWidth = 1.2;
      ctx.stroke();
      ctx.beginPath();
      ctx.ellipse(cx, cy, R * 1.32, R * 0.44, -torusAngle * 0.28, 0, Math.PI * 2);
      ctx.strokeStyle = "rgba(168, 85, 247, 0.18)";
      ctx.lineWidth = 1.1;
      ctx.stroke();
      ctx.restore();

      for (let k = 0; k < 5; k++) {
        ctx.beginPath();
        const sy = cy + (k - 2) * 28;
        ctx.moveTo(cx + R * 0.5, sy);
        ctx.bezierCurveTo(
          cx + R * 1.4,
          sy - Math.sin(torusAngle + k) * 26,
          w * 0.85,
          cy + (k - 2) * 42,
          w - 4,
          18 + k * 54
        );
        ctx.strokeStyle = k % 2 === 0 ? "rgba(255, 59, 92, 0.35)" : "rgba(0, 240, 255, 0.32)";
        ctx.lineWidth = 1;
        ctx.stroke();
      }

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
        const size = 0.8 + p.depth * 1.65;
        if ((p.i + p.j) % 19 === 0 && p.depth > 0.62) {
          ctx.fillStyle = isUp ? `rgba(0, 240, 255, ${alpha})` : `rgba(255, 59, 92, ${alpha})`;
          ctx.beginPath();
          ctx.arc(p.x, p.y, size + 1.4, 0, Math.PI * 2);
          ctx.fill();
        } else if ((p.i * 3 + p.j) % 29 === 0 && p.depth > 0.55) {
          ctx.fillStyle = `rgba(255, 176, 32, ${alpha})`;
          ctx.beginPath();
          ctx.arc(p.x, p.y, size + 0.9, 0, Math.PI * 2);
          ctx.fill();
        } else {
          ctx.fillStyle = `rgba(186, 208, 245, ${alpha * 0.72})`;
          ctx.fillRect(p.x, p.y, size, size);
        }
      }

      ctx.font = "700 10px monospace";
      ctx.fillStyle = "#e8f4ff";
      ctx.textAlign = "center";
      ctx.fillText(`${focusSymbol || "MT5"} · SCORE ${score.toFixed(0)}`, cx, h - 8);
    }

    requestAnimationFrame(animateTorus);
  }

  // ===== PANEL 4: WATCH RIVER =====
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
        ctx.fillStyle = d >= 0 ? (d > 0.25 ? "#00f0ff" : "#3b82f6") : (d < -0.25 ? "#ff3b5c" : "#ffb020");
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
        ctx.fillStyle = b.delta >= 0 ? "rgba(0, 240, 255, 0.8)" : "rgba(16, 229, 155, 0.7)";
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
        ctx.fillStyle = "rgba(168, 85, 247, 0.8)";
        ctx.fillRect(i * (bw + 1.5), h - bh, bw, bh);
      });
    }

    const rs = setupHiDPI($("canvas-river-stacked"));
    if (rs) {
      const { ctx, w, h } = rs;
      ctx.clearRect(0, 0, w, h);
      const sub = river.slice(-30);
      const layerColors = ["#1d4ed8", "#6d28d9", "#db2777", "#f97316", "#facc15"];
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

  // ===== PANEL 5: EDGE OSCILLATOR =====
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

    ctx.strokeStyle = "rgba(255,255,255,0.12)";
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
    grad.addColorStop(0, "rgba(0, 240, 255, 0.34)");
    grad.addColorStop(1, "rgba(0, 240, 255, 0.02)");
    ctx.fillStyle = grad;
    ctx.fill();

    [
      { key: "model", color: "#00f0ff", lw: 1.8 },
      { key: "book", color: "#ffb020", lw: 1.2 },
      { key: "sharp", color: "#a855f7", lw: 1.3 },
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

  // ===== PANEL 6: MONTE CARLO =====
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
    allPaths.forEach((p) => p.forEach((v) => {
      if (v < minV) minV = v;
      if (v > maxV) maxV = v;
    }));
    const span = Math.max(maxV - minV, 0.2);
    const mapY = (v) => h - 6 - ((v - minV) / span) * (h - 12);

    ctx.strokeStyle = "rgba(255,255,255,0.16)";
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
      ctx.strokeStyle = "rgba(255, 59, 92, 0.36)";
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
      ctx.strokeStyle = "rgba(0, 240, 255, 0.42)";
      ctx.lineWidth = 1;
      ctx.stroke();
    });
  }

  // ===== PANEL 7: SCORE LADDER =====
  function renderScoreLadder(rows) {
    if (!rows || !rows.length) return;
    const actMap = T("action_map");
    const container = $("score-ladder");
    container.innerHTML = rows
      .map((r, idx) => {
        const sc = Number(r.score || 0);
        const badgeCls = sc >= 60 ? "high" : sc >= 50 ? "mid" : "low";
        const gaugeColor = sc >= 60 ? "#00f0ff" : sc >= 50 ? "#ffb020" : "#ff3b5c";
        const edge = Number(r.edge_cents || 0);
        const edgeCls = edge >= 2.5 ? "cyan" : edge >= 0 ? "emerald" : "coral";
        const selCls = r.symbol === focusSymbol ? "selected" : "";
        const tunedSet = new Set(latestState?.header?.tuned_symbols || ["XAUUSDz", "USTECz", "BTCUSDz"]);
        const tStar = tunedSet.has(r.symbol) ? `<span class="tuned-star">★</span>` : "";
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
        ctx.strokeStyle = r.score >= 60 ? "#00f0ff" : "#ffb020";
        ctx.lineWidth = 1.3;
        ctx.stroke();
      }
    });
  }

  // ===== PANEL 9: SCORE MIX =====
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
        "#1d4ed8", "#2563eb", "#0ea5e9", "#00f0ff", "#10e59b", "#84cc16",
        "#facc15", "#fbbf24", "#f97316", "#fb7185", "#ff3b5c", "#e11d48",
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
      ctx.strokeStyle = "rgba(0, 240, 255, 0.25)";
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
        ctx.arc(x, y, pt.score >= 60 ? 2.8 : 2.0, 0, Math.PI * 2);
        ctx.fillStyle = pt.score >= 60 ? "#00f0ff" : pt.score >= 50 ? "#ffb020" : "#ff3b5c";
        ctx.fill();
      });
    }
  }

  // ===== PANEL 10: TRADE TAPE (100% REAL MT5 POSITIONS) =====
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
        ctx.strokeStyle = "rgba(0, 240, 255, 0.7)";
        ctx.lineWidth = 1.4;
        ctx.stroke();

        pts.forEach((p, i) => {
          if (i % 2 !== 0 && !p.has_fill) return;
          const x = (i / (pts.length - 1)) * (w - 12) + 6;
          const y = h - 8 - ((p.price - min) / span) * (h - 16);
          const rad = p.has_fill ? 6.5 : Math.min(5, Math.max(2.2, Number(p.size || 2) * 0.4));
          ctx.beginPath();
          ctx.arc(x, y, rad, 0, Math.PI * 2);
          ctx.fillStyle = p.side === "buy" ? "rgba(16, 229, 155, 0.55)" : "rgba(255, 59, 92, 0.55)";
          ctx.fill();
          ctx.strokeStyle = p.side === "buy" ? "#10e59b" : "#ff3b5c";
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
              <span class="${p.side === "buy" ? "emerald" : "coral"}">${p.side.toUpperCase()} ${p.symbol} ${p.volume}${beTag}</span>
              <span class="${pnl >= 0 ? "emerald" : "coral"}">${fmtUSD(pnl, true)}</span>
              <button class="mini-btn coral-btn" onclick="window.__closeMt5('${p.ticket}')">${closeLbl}</button>
            </div>`;
        })
        .join("");
    }
  }

  // ===== PANEL 11: AGENT LOG =====
  function renderAgentLog(logs) {
    if (!logs) return;
    const tagMap = T("tag_map");
    $("agent-log-list").innerHTML = logs
      .map(
        (l) => `
      <div class="log-row">
        <span class="log-ts">${l.ts}</span>
        <span class="log-tag ${l.tag}">${tagMap[l.tag] || l.tag}</span>
        <span class="log-mkt">${l.market}</span>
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
    $("hdr-focus-price").textContent = fmtPrice(hdr.focus_price, hdr.focus_digits);
    $("hdr-scans").textContent = String(hdr.scan_count || 0);
    const edgeEl = $("hdr-edge");
    const e = Number(hdr.best_edge_cents || 0);
    edgeEl.textContent = `${e >= 0 ? "+" : ""}${e.toFixed(1)}¢`;
    edgeEl.className = `kpi-val ${e >= 2.5 ? "cyan" : e >= 0 ? "emerald" : "coral"}`;
    $("hdr-prob").textContent = Number(hdr.model_prob || 0.5).toFixed(3);
    $("hdr-cycle").textContent = `#${hdr.cycle_num || 1} · ${hdr.cycle_countdown || "5:00"}`;
    $("hdr-utc").textContent = hdr.utc_time || "--:--:-- UTC";

    $("btn-pairs").textContent = T("btn_pairs")(hdr.active_count || 0);
    periodOverride = hdr.period_override || "AUTO";
    document.querySelectorAll("#precision-pills .prec-pill").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-prec") === periodOverride);
    });

    const pill = $("mt5-status-pill");
    if (hdr.mt5_connected) {
      const algoStr = hdr.experts_trade_allowed ? T("algo_on") : T("algo_locked");
      pill.textContent = `MT5 ${hdr.mt5_server} · ${fmtUSD(hdr.mt5_equity)} · ${algoStr}`;
      pill.className = "status-pill";
    } else {
      pill.textContent = T("mt5_disc");
      pill.className = "status-pill offline";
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
    renderTradingBlocks(state.trading_blocks, state.ai_rationale);
    renderSniperCards(state.sniper_cards);
    renderAlphaArena(state.alpha_arena, state.tuned_profiles);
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
              <span class="dim" style="font-size:8.5px">${c.category}</span>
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
        ? "🎯 主力三品种 Walk-Forward (60%样本内 / 40%样本外 · 含Exness成本滑点) 专项调优参数包"
        : "🎯 Dedicated Walk-Forward Tuned Profiles (60% IS / 40% OOS · Exness Cost + Slippage)";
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

  // ===== ALPHA LAB MODAL (6-FAMILY HIGH-WIN-RATE EXPLORATION) =====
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
          <span class="emerald">${lang === "zh" ? "胜率" : "WR"} ${d.win_rate_pct}% · OOS ${d.oos_win_rate_pct}% · PF ${d.profit_factor}</span>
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
      <div class="pipe-card" style="border-color:rgba(0,240,255,0.4)">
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

  // ===== WEBSOCKET =====
  function connectWS() {
    const proto = location.protocol === "https:" ? "wss" : "ws";
    const ws = new WebSocket(`${proto}://${location.host}/ws/live`);
    ws.onmessage = (ev) => {
      try {
        applyState(JSON.parse(ev.data));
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

    document.querySelectorAll("#warroom-nav .nav-tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        const view = btn.getAttribute("data-view") || "warroom";
        playHudChime(700, 0.06);
        document.body.className = `view-${view}`;
        document.querySelectorAll("#warroom-nav .nav-tab").forEach((b) => {
          b.classList.toggle("active", b.getAttribute("data-view") === view);
        });
        requestAnimationFrame(() => {
          drawTradingBlockConduits();
          if (tvChart && $("tv-chart") && $("tv-chart").clientWidth > 20) {
            tvChart.applyOptions({ width: $("tv-chart").clientWidth });
          }
          if (latestState) applyState(latestState);
        });
      });
    });

    window.addEventListener("resize", () => {
      requestAnimationFrame(drawTradingBlockConduits);
    });

    const arenaAuto = $("btn-arena-auto");
    if (arenaAuto) {
      arenaAuto.addEventListener("click", async () => {
        await window.__pinAlpha("AUTO");
        showToast(lang === "zh" ? "已切换为自动优选冠军策略" : "Switched to Auto Champion selector");
      });
    }
    const arenaRef = $("btn-arena-refresh");
    if (arenaRef) {
      arenaRef.addEventListener("click", async () => {
        showToast(lang === "zh" ? "正在重新运行 6 策略家族回测..." : "Re-running 6-family VectorBT backtest...");
        await fetch("/api/backtest/run", { method: "POST" });
      });
    }

    // Bilingual toggle + SFX + Compounding Profiles + News Shield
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

    // Pair selector modal triggers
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
          body: JSON.stringify({ symbols: syms, focus_symbol: syms.includes(focusSymbol) ? focusSymbol : syms[0], run_backtest: true }),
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

    // Sub-minute 5s/15s/30s & MTF precision pills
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

    // Alpha Lab modal controls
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

    $("btn-kill").addEventListener("click", async () => {
      const next = !(latestState?.header?.kill_switch);
      await fetch("/api/control/kill-switch", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ enabled: next, close_all_mt5: false }),
      });
    });
  }

  window.addEventListener("DOMContentLoaded", async () => {
    initLightweightChart();
    bindControls();
    applyLanguage();
    animateCyberBackground();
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
    if (focusSymbol) await refreshCandles(focusSymbol, periodOverride);
    connectWS();
  });
})();
