#!/usr/bin/env python3
"""
Generate the self-contained interactive HTML report:
  reports/ai-math-progress-2026/ai_math_progress_2025_2026.html

Zero external CDN dependencies (all charts rendered via interactive native SVG/JS)
and built-in client-side AbortController timeout mechanism for external URLs.
"""

from __future__ import annotations

import json
from pathlib import Path

from data import (
    COMPARISON_MATRIX,
    CONJECTURES_SCORECARD,
    FIRST_PROOF_BATCH3,
    FM_PROGRESSION,
    LEADERBOARD_TOP,
    MILESTONES,
    REPORT_META,
)

BASE_DIR = Path(__file__).parent
SOURCE_JSON = BASE_DIR / "source_status.json"
OUT_HTML = BASE_DIR / "ai_math_progress_2025_2026.html"


def main() -> None:
    source_data = json.loads(SOURCE_JSON.read_text(encoding="utf-8"))
    payload = {
        "meta": REPORT_META,
        "milestones": MILESTONES,
        "fm_progression": FM_PROGRESSION,
        "leaderboard_top": LEADERBOARD_TOP,
        "first_proof_batch3": FIRST_PROOF_BATCH3,
        "comparison_matrix": COMPARISON_MATRIX,
        "conjectures": CONJECTURES_SCORECARD,
        "source_data": source_data,
    }
    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    html = f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{REPORT_META['title_zh']}</title>
  <style>
    :root {{
      --bg: #f8fafc;
      --surface: #ffffff;
      --surface-alt: #f1f5f9;
      --text: #0f172a;
      --text-muted: #475569;
      --border: #e2e8f0;
      --navy: #1b365d;
      --openai: #0284c7;
      --openai-bg: #e0f2fe;
      --anthropic: #ea580c;
      --anthropic-bg: #ffedd5;
      --google: #16a34a;
      --google-bg: #dcfce7;
      --accent: #2563eb;
      --shadow: 0 4px 16px rgba(15, 23, 42, 0.06);
      --radius: 12px;
    }}
    [data-theme="dark"] {{
      --bg: #0b1120;
      --surface: #111827;
      --surface-alt: #1e293b;
      --text: #f1f5f9;
      --text-muted: #94a3b8;
      --border: #334155;
      --navy: #1e3a8a;
      --openai: #38bdf8;
      --openai-bg: rgba(56, 189, 248, 0.16);
      --anthropic: #fb923c;
      --anthropic-bg: rgba(251, 146, 60, 0.16);
      --google: #4ade80;
      --google-bg: rgba(74, 222, 128, 0.16);
      --accent: #60a5fa;
      --shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.6;
      transition: background 0.2s, color 0.2s;
    }}
    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}

    .hero {{
      background: linear-gradient(135deg, #0f172a 0%, #1b365d 55%, #1e40af 100%);
      color: #f8fafc;
      padding: 28px 24px 24px;
      border-bottom: 1px solid rgba(255,255,255,0.1);
    }}
    .container {{
      max-width: 1320px;
      margin: 0 auto;
    }}
    .hero-top {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 16px;
      flex-wrap: wrap;
    }}
    .hero h1 {{
      font-size: clamp(1.4rem, 2.5vw, 2.05rem);
      font-weight: 800;
      letter-spacing: -0.02em;
      margin-bottom: 6px;
    }}
    .hero-sub {{
      color: #cbd5e1;
      font-size: 0.96rem;
      max-width: 880px;
    }}
    .hero-meta {{
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      margin-top: 14px;
      font-size: 0.82rem;
    }}
    .pill {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 10px;
      border-radius: 999px;
      background: rgba(255,255,255,0.13);
      color: #f1f5f9;
      font-weight: 500;
    }}
    .theme-btn {{
      background: rgba(255,255,255,0.14);
      color: #fff;
      border: 1px solid rgba(255,255,255,0.25);
      padding: 8px 14px;
      border-radius: 8px;
      cursor: pointer;
      font-size: 0.86rem;
      font-weight: 600;
    }}
    .theme-btn:hover {{ background: rgba(255,255,255,0.22); }}

    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 14px;
      margin: 20px auto;
      padding: 0 24px;
      max-width: 1368px;
    }}
    .kpi-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px 18px;
      box-shadow: var(--shadow);
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    .kpi-label {{
      font-size: 0.8rem;
      color: var(--text-muted);
      font-weight: 600;
    }}
    .kpi-value {{
      font-size: 1.65rem;
      font-weight: 800;
      color: var(--text);
      line-height: 1.2;
    }}
    .kpi-sub {{
      font-size: 0.78rem;
      color: var(--text-muted);
    }}

    .tabs-bar {{
      position: sticky;
      top: 0;
      z-index: 20;
      background: var(--surface);
      border-top: 1px solid var(--border);
      border-bottom: 1px solid var(--border);
      padding: 0 24px;
      box-shadow: 0 2px 10px rgba(0,0,0,0.04);
    }}
    .tabs-inner {{
      max-width: 1320px;
      margin: 0 auto;
      display: flex;
      gap: 6px;
      overflow-x: auto;
    }}
    .tab-btn {{
      border: none;
      background: transparent;
      color: var(--text-muted);
      font-size: 0.92rem;
      font-weight: 600;
      padding: 14px 16px;
      cursor: pointer;
      border-bottom: 3px solid transparent;
      white-space: nowrap;
      transition: all 0.15s;
    }}
    .tab-btn:hover {{ color: var(--text); }}
    .tab-btn.active {{
      color: var(--accent);
      border-bottom-color: var(--accent);
    }}

    main {{
      max-width: 1368px;
      margin: 0 auto;
      padding: 22px 24px 64px;
    }}
    .panel {{ display: none; }}
    .panel.active {{ display: block; }}

    .controls {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 14px 16px;
      margin-bottom: 18px;
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      box-shadow: var(--shadow);
    }}
    .controls input[type="search"], .controls select {{
      background: var(--surface-alt);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 12px;
      font-size: 0.88rem;
      outline: none;
    }}
    .controls input[type="search"] {{ min-width: 220px; flex: 1; }}
    .chip-group {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .chip {{
      border: 1px solid var(--border);
      background: var(--surface-alt);
      color: var(--text-muted);
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 0.82rem;
      font-weight: 600;
      cursor: pointer;
    }}
    .chip.active {{
      background: var(--accent);
      color: #fff;
      border-color: var(--accent);
    }}

    .badge {{
      display: inline-flex;
      align-items: center;
      padding: 2px 9px;
      border-radius: 999px;
      font-size: 0.76rem;
      font-weight: 700;
      white-space: nowrap;
    }}
    .org-openai {{ background: var(--openai-bg); color: var(--openai); }}
    .org-anthropic {{ background: var(--anthropic-bg); color: var(--anthropic); }}
    .org-google {{ background: var(--google-bg); color: var(--google); }}
    .org-both {{ background: #f3e8ff; color: #7e22ce; }}
    .org-other {{ background: var(--surface-alt); color: var(--text-muted); }}

    .st-verified-lean {{ background: #dcfce7; color: #166534; }}
    .st-verified {{ background: #dbeafe; color: #1e40af; }}
    .st-partial {{ background: #fef3c7; color: #92400e; }}
    .st-unverified {{ background: #fee2e2; color: #991b1b; }}
    .st-benchmark {{ background: #ede9fe; color: #5b21b6; }}
    [data-theme="dark"] .st-verified-lean {{ background: rgba(34,197,94,0.2); color: #86efac; }}
    [data-theme="dark"] .st-verified {{ background: rgba(59,130,246,0.2); color: #93c5fd; }}
    [data-theme="dark"] .st-partial {{ background: rgba(245,158,11,0.2); color: #fcd34d; }}
    [data-theme="dark"] .st-unverified {{ background: rgba(239,68,68,0.2); color: #fca5a5; }}
    [data-theme="dark"] .st-benchmark {{ background: rgba(139,92,246,0.2); color: #c4b5fd; }}

    .timeline-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
      gap: 16px;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 18px;
      box-shadow: var(--shadow);
      display: flex;
      flex-direction: column;
      gap: 10px;
      transition: transform 0.15s, border-color 0.15s;
    }}
    .card:hover {{
      transform: translateY(-2px);
      border-color: var(--accent);
    }}
    .card-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }}
    .card-date {{
      font-size: 0.8rem;
      font-weight: 700;
      color: var(--text-muted);
      font-variant-numeric: tabular-nums;
    }}
    .card-title {{
      font-size: 1.03rem;
      font-weight: 700;
      line-height: 1.38;
    }}
    .card-model {{
      font-size: 0.82rem;
      color: var(--text-muted);
    }}
    .card-metrics {{
      background: var(--surface-alt);
      border-left: 3px solid var(--accent);
      padding: 8px 10px;
      border-radius: 6px;
      font-size: 0.84rem;
      font-weight: 600;
    }}
    .card-summary {{
      font-size: 0.88rem;
      color: var(--text);
    }}
    .card-caveat {{
      font-size: 0.8rem;
      color: var(--text-muted);
      background: var(--surface-alt);
      padding: 7px 10px;
      border-radius: 6px;
    }}
    .card-foot {{
      margin-top: auto;
      padding-top: 8px;
      border-top: 1px dashed var(--border);
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      font-size: 0.8rem;
    }}
    .btn {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 6px 12px;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--surface-alt);
      color: var(--text);
      font-size: 0.82rem;
      font-weight: 600;
      cursor: pointer;
    }}
    .btn:hover {{ border-color: var(--accent); color: var(--accent); }}
    .btn-primary {{
      background: var(--accent);
      color: #fff;
      border-color: var(--accent);
    }}
    .btn-primary:hover {{ opacity: 0.92; color: #fff; }}

    .table-wrap {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      overflow-x: auto;
      box-shadow: var(--shadow);
      margin-bottom: 20px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.87rem;
    }}
    th, td {{
      padding: 12px 14px;
      border-bottom: 1px solid var(--border);
      text-align: left;
      vertical-align: top;
    }}
    th {{
      background: var(--surface-alt);
      font-weight: 700;
      color: var(--text);
      white-space: nowrap;
    }}
    tr:last-child td {{ border-bottom: none; }}

    .compare-hero {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
      gap: 16px;
      margin-bottom: 18px;
    }}
    .lab-box {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-top: 4px solid var(--openai);
      border-radius: var(--radius);
      padding: 18px;
      box-shadow: var(--shadow);
    }}
    .lab-box.anthropic {{ border-top-color: var(--anthropic); }}
    .lab-box h3 {{ font-size: 1.15rem; margin-bottom: 8px; }}
    .lab-box ul {{ padding-left: 18px; font-size: 0.88rem; color: var(--text-muted); }}
    .lab-box li {{ margin-bottom: 5px; }}

    .chart-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 18px 20px;
      box-shadow: var(--shadow);
      margin-bottom: 20px;
    }}
    .chart-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      margin-bottom: 12px;
    }}
    .chart-title {{ font-size: 1.05rem; font-weight: 700; }}
    .chart-sub {{ font-size: 0.82rem; color: var(--text-muted); }}
    .svg-wrap {{ width: 100%; overflow-x: auto; position: relative; }}
    .tooltip {{
      position: fixed;
      pointer-events: none;
      background: #0f172a;
      color: #f8fafc;
      padding: 8px 12px;
      border-radius: 8px;
      font-size: 0.8rem;
      box-shadow: 0 8px 24px rgba(0,0,0,0.3);
      z-index: 999;
      display: none;
      max-width: 280px;
    }}

    .bar-row {{
      display: grid;
      grid-template-columns: 165px 1fr 64px;
      align-items: center;
      gap: 10px;
      margin-bottom: 9px;
      font-size: 0.84rem;
    }}
    .bar-track {{
      background: var(--surface-alt);
      border-radius: 6px;
      height: 18px;
      overflow: hidden;
      position: relative;
    }}
    .bar-fill {{
      height: 100%;
      border-radius: 6px;
      transition: width 0.4s ease;
    }}

    .timeout-banner {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 4px solid var(--accent);
      border-radius: var(--radius);
      padding: 14px 18px;
      margin-bottom: 16px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 14px;
      box-shadow: var(--shadow);
    }}
    .modal-backdrop {{
      position: fixed;
      inset: 0;
      background: rgba(15, 23, 42, 0.6);
      display: none;
      align-items: center;
      justify-content: center;
      z-index: 100;
      padding: 16px;
    }}
    .modal-backdrop.open {{ display: flex; }}
    .modal {{
      background: var(--surface);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 14px;
      max-width: 640px;
      width: 100%;
      padding: 22px;
      box-shadow: 0 20px 50px rgba(0,0,0,0.35);
      max-height: 85vh;
      overflow-y: auto;
    }}
    .modal-head {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
      margin-bottom: 12px;
    }}
    @media (max-width: 700px) {{
      .timeline-grid {{ grid-template-columns: 1fr; }}
      .bar-row {{ grid-template-columns: 120px 1fr 54px; }}
    }}
  </style>
</head>
<body>
  <header class="hero">
    <div class="container">
      <div class="hero-top">
        <div>
          <h1 id="report-title"></h1>
          <p class="hero-sub" id="report-subtitle"></p>
        </div>
        <button class="theme-btn" id="theme-toggle">切换深色/浅色模式</button>
      </div>
      <div class="hero-meta">
        <span class="pill">统计范围：2024.06 – 2026.12.10</span>
        <span class="pill">核心聚焦：OpenAI × Anthropic</span>
        <span class="pill">内置超时保护：AbortController + 离线降级摘要</span>
        <span class="pill">配套文件：ai_math_progress_2025_2026.xlsx</span>
      </div>
    </div>
  </header>

  <section class="kpi-grid" id="kpi-grid"></section>

  <nav class="tabs-bar">
    <div class="tabs-inner">
      <button class="tab-btn active" data-tab="timeline">1. 重大突破时间线</button>
      <button class="tab-btn" data-tab="compare">2. OpenAI vs Anthropic 对比</button>
      <button class="tab-btn" data-tab="benchmarks">3. 基准演进与交互图表</button>
      <button class="tab-btn" data-tab="conjectures">4. 开放问题与猜想核查榜</button>
      <button class="tab-btn" data-tab="sources">5. 一手来源与超时检测器</button>
    </div>
  </nav>

  <main>
    <!-- Tab 1: Timeline -->
    <section id="panel-timeline" class="panel active">
      <div class="controls">
        <input type="search" id="tl-search" placeholder="搜索模型、定理、猜想或关键词（如 Lean、黎曼、庞加莱、Fable、GPT-6）..." />
        <select id="tl-org">
          <option value="all">全部机构</option>
          <option value="OpenAI">OpenAI</option>
          <option value="Anthropic">Anthropic</option>
          <option value="Other">Google DeepMind / 社区</option>
        </select>
        <select id="tl-status">
          <option value="all">全部验证状态</option>
          <option value="已独立形式化验证">已独立形式化验证</option>
          <option value="已验证">已验证</option>
          <option value="部分验证/评审中">部分验证/评审中</option>
          <option value="待验证声明">待验证声明</option>
          <option value="基准里程碑">基准里程碑</option>
        </select>
        <select id="tl-lean">
          <option value="all">Lean 形式化：全部</option>
          <option value="yes">仅含 Lean 证明</option>
        </select>
        <select id="tl-sort">
          <option value="desc">最新优先</option>
          <option value="asc">时间正序</option>
        </select>
        <span id="tl-count" style="font-size:0.84rem;color:var(--text-muted);font-weight:600;"></span>
      </div>
      <div class="timeline-grid" id="timeline-grid"></div>
    </section>

    <!-- Tab 2: OpenAI vs Anthropic -->
    <section id="panel-compare" class="panel">
      <div class="compare-hero">
        <div class="lab-box">
          <h3 style="color:var(--openai);">OpenAI 数学路线画像</h3>
          <ul>
            <li><strong>核心策略</strong>：通用大规模 RL + 测试时深度思考（单题均耗时 ~3h Pro）+ 大规模开放题扫描（4,000 题漏斗）。</li>
            <li><strong>基准优势</strong>：FrontierMath Erdős（68道真开放题）包揽前二（GPT-6.2 Sol 11.8%、Astra 10.3%）；First Proof Batch 3 单次调用 7/10 仅需 $36。</li>
            <li><strong>代表成果</strong>：IMO 2025 35/42、Erdős #90 单位距离猜想证伪（120万行 Lean）、Ten Proofs、Navier–Stokes（外力版）、开源 `openai/math`（736篇手稿）、声称证伪 4D 光滑庞加莱猜想（待核查）。</li>
          </ul>
        </div>
        <div class="lab-box anthropic">
          <h3 style="color:var(--anthropic);">Anthropic 数学路线画像</h3>
          <ul>
            <li><strong>核心策略</strong>：Claude Code 多智能体自治协作（60+ 子智能体相互审稿/查文献/写验证代码）+ Prove2Me 超大规模 Lean 工程化。</li>
            <li><strong>基准优势</strong>：Claude Fable 5.2 以 95.1% 登顶 FrontierMath Tiers 1–3 (v2) 总榜 #1，Tier 4 达 100%，AIME 2025 达 100%。</li>
            <li><strong>代表成果</strong>：证伪 1939 雅可比猜想（Fable 5）、黎曼 ζ 零点下界 41.6%→67.2%（Lean）、全球首个完整费马大定理 Lean 证明（1,300万行）、黎曼猜想 1,700万行 Lean 获社区 4 内核独立认证；另涉 abc 猜想等未公布证明声明。</li>
          </ul>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th style="width:16%;">对比维度</th>
              <th style="width:29%;color:var(--openai);">OpenAI</th>
              <th style="width:29%;color:var(--anthropic);">Anthropic</th>
              <th style="width:26%;">核心差异与洞察</th>
            </tr>
          </thead>
          <tbody id="compare-tbody"></tbody>
        </table>
      </div>
    </section>

    <!-- Tab 3: Benchmarks & Charts -->
    <section id="panel-benchmarks" class="panel">
      <div class="chart-card">
        <div class="chart-header">
          <div>
            <div class="chart-title">FrontierMath Tiers 1–3 演进曲线（2024.06 – 2026.11）</div>
            <div class="chart-sub">鼠标悬停节点查看具体模型、得分与 v1/v2 口径说明（2026年6月 Epoch AI 发布 v2 修正 42% 题目错误）</div>
          </div>
          <div class="chip-group">
            <button class="chip active" id="toggle-openai">OpenAI</button>
            <button class="chip active" id="toggle-anthropic">Anthropic</button>
            <button class="chip active" id="toggle-v1">包含早期 v1 数据</button>
          </div>
        </div>
        <div class="svg-wrap" id="fm-line-chart"></div>
      </div>

      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(380px,1fr));gap:18px;">
        <div class="chart-card">
          <div class="chart-header">
            <div>
              <div class="chart-title">FrontierMath Tiers 1–3 & Tier 4 (v2) 顶尖榜单</div>
              <div class="chart-sub">“已知答案”高难研究题已于 2026 年秋全面接近或达到 100% 饱和</div>
            </div>
          </div>
          <div id="bar-fm-top"></div>
        </div>

        <div class="chart-card">
          <div class="chart-header">
            <div>
              <div class="chart-title">FrontierMath Erdős（68道真开放题 Lean 证明）</div>
              <div class="chart-sub">固定 $300 预算 + 72 小时 + 必须通过 Lean Comparator 检验，揭示真实研究鸿沟</div>
            </div>
          </div>
          <div id="bar-fm-erdos"></div>
        </div>
      </div>

      <div class="chart-card">
        <div class="chart-header">
          <div>
            <div class="chart-title">First Proof Batch 3（2026年10月）自然语言研究证明盲评</div>
            <div class="chart-sub">30 位数学家对 10 道未公开前沿题盲审：对比正确题数、均分与推理成本</div>
          </div>
        </div>
        <div class="table-wrap" style="box-shadow:none;margin-bottom:0;">
          <table>
            <thead>
              <tr>
                <th>评测系统</th>
                <th>提供方 / 模型构成</th>
                <th>正确题数 (/10)</th>
                <th>专家均分 (-1 ~ +1)</th>
                <th>总成本 ($)</th>
                <th>允许联网</th>
              </tr>
            </thead>
            <tbody id="fp-tbody"></tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- Tab 4: Conjectures Scorecard -->
    <section id="panel-conjectures" class="panel">
      <div class="controls">
        <input type="search" id="cj-search" placeholder="筛选猜想、机构或关键词..." />
        <div class="chip-group" id="cj-chips">
          <button class="chip active" data-st="all">全部 (12)</button>
          <button class="chip" data-st="已独立形式化验证">已独立形式化验证</button>
          <button class="chip" data-st="已验证">已验证</button>
          <button class="chip" data-st="部分验证/评审中">部分验证/评审中</button>
          <button class="chip" data-st="待验证声明">待验证声明</button>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>问题 / 猜想</th>
              <th>提出背景</th>
              <th>机构与模型</th>
              <th>公布日期</th>
              <th>成果性质</th>
              <th>Lean 状态</th>
              <th>当前核查结论</th>
              <th>关键细节与学界评议</th>
            </tr>
          </thead>
          <tbody id="cj-tbody"></tbody>
        </table>
      </div>
    </section>

    <!-- Tab 5: Sources & Timeout Checker -->
    <section id="panel-sources" class="panel">
      <div class="timeout-banner">
        <div>
          <div style="font-weight:700;font-size:0.98rem;">页面访问超时保护机制（AbortController + 离线降级摘要）</div>
          <div style="font-size:0.83rem;color:var(--text-muted);" id="server-check-meta"></div>
        </div>
        <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">
          <label style="font-size:0.84rem;font-weight:600;">
            超时阈值：<span id="timeout-val">5</span> 秒
            <input type="range" id="timeout-slider" min="1" max="15" value="5" style="vertical-align:middle;margin-left:6px;" />
          </label>
          <button class="btn btn-primary" id="btn-check-all">批量浏览器端超时检测</button>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>机构/分类</th>
              <th>来源标题与链接</th>
              <th>日期</th>
              <th>构建时检测状态（5s超时）</th>
              <th>浏览器实时超时探测</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody id="src-tbody"></tbody>
        </table>
      </div>
    </section>
  </main>

  <div class="tooltip" id="chart-tooltip"></div>

  <div class="modal-backdrop" id="modal-backdrop">
    <div class="modal">
      <div class="modal-head">
        <div>
          <h3 id="modal-title" style="font-size:1.1rem;"></h3>
          <div id="modal-meta" style="font-size:0.82rem;color:var(--text-muted);margin-top:4px;"></div>
        </div>
        <button class="btn" id="modal-close">关闭</button>
      </div>
      <div id="modal-body" style="font-size:0.9rem;display:flex;flex-direction:column;gap:10px;"></div>
    </div>
  </div>

  <script>
    const DATA = {data_json};

    // Theme toggle
    const themeBtn = document.getElementById('theme-toggle');
    const savedTheme = localStorage.getItem('mathai_theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    themeBtn.addEventListener('click', () => {{
      const cur = document.documentElement.getAttribute('data-theme');
      const next = cur === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      localStorage.setItem('mathai_theme', next);
      renderLineChart();
    }});

    // Header & KPIs
    document.getElementById('report-title').textContent = DATA.meta.title_zh;
    document.getElementById('report-subtitle').textContent = DATA.meta.subtitle_zh;

    const srcSummary = DATA.source_data.summary || {{}};
    const kpis = [
      {{ label: '收录重大突破里程碑', val: DATA.milestones.length + ' 项', sub: '覆盖 OpenAI、Anthropic 及关键对照' }},
      {{ label: '获独立 Lean 形式化认证', val: DATA.milestones.filter(m => m.status === '已独立形式化验证').length + ' 项', sub: '含 FLT (1300万行) 与 RH (1700万行)' }},
      {{ label: 'FrontierMath T1-3 榜首', val: '95.1%', sub: 'Anthropic Claude Fable 5.2 (98模型 #1)' }},
      {{ label: 'FrontierMath Tier 4', val: '100% 饱和', sub: 'GPT-6.1 Sol / 6.2 Astra / Fable 5.2' }},
      {{ label: 'FrontierMath Erdős 榜首', val: '11.8%', sub: 'OpenAI GPT-6.2 Sol (#1), Astra 10.3% (#2)' }},
      {{ label: '来源超时检测 (5s阈值)', val: `${{srcSummary.reachable || 0}}/${{DATA.source_data.total || 0}} 直连`, sub: `反爬受限 ${{srcSummary.restricted || 0}} · 超时 0` }},
    ];
    document.getElementById('kpi-grid').innerHTML = kpis.map(k => `
      <div class="kpi-card">
        <div class="kpi-label">${{k.label}}</div>
        <div class="kpi-value">${{k.val}}</div>
        <div class="kpi-sub">${{k.sub}}</div>
      </div>
    `).join('');

    // Tabs
    document.querySelectorAll('.tab-btn').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
        btn.classList.add('active');
        document.getElementById('panel-' + btn.dataset.tab).classList.add('active');
        if (btn.dataset.tab === 'benchmarks') renderLineChart();
      }});
    }});

    function orgClass(org) {{
      if (org.includes('OpenAI') && org.includes('Anthropic')) return 'org-both';
      if (org.includes('OpenAI')) return 'org-openai';
      if (org.includes('Anthropic')) return 'org-anthropic';
      if (org.includes('Google')) return 'org-google';
      return 'org-other';
    }}
    function statusClass(st) {{
      return {{
        '已独立形式化验证': 'st-verified-lean',
        '已验证': 'st-verified',
        '部分验证/评审中': 'st-partial',
        '待验证声明': 'st-unverified',
        '基准里程碑': 'st-benchmark',
      }}[st] || 'org-other';
    }}

    const sourceMap = Object.fromEntries((DATA.source_data.sources || []).map(s => [s.id, s]));

    // Tab 1: Timeline
    function renderTimeline() {{
      const q = document.getElementById('tl-search').value.trim().toLowerCase();
      const org = document.getElementById('tl-org').value;
      const st = document.getElementById('tl-status').value;
      const lean = document.getElementById('tl-lean').value;
      const sort = document.getElementById('tl-sort').value;

      let list = DATA.milestones.filter(m => {{
        if (org === 'OpenAI' && !m.org.includes('OpenAI')) return false;
        if (org === 'Anthropic' && !m.org.includes('Anthropic')) return false;
        if (org === 'Other' && (m.org.includes('OpenAI') || m.org.includes('Anthropic'))) return false;
        if (st !== 'all' && m.status !== st) return false;
        if (lean === 'yes' && !m.lean.startsWith('是') && !m.lean.includes('Lean')) return false;
        if (q) {{
          const hay = (m.title + ' ' + m.model + ' ' + m.domain + ' ' + m.summary + ' ' + m.metrics + ' ' + m.caveats).toLowerCase();
          if (!hay.includes(q)) return false;
        }}
        return true;
      }});

      list.sort((a, b) => sort === 'desc' ? b.date.localeCompare(a.date) : a.date.localeCompare(b.date));
      document.getElementById('tl-count').textContent = `显示 ${{list.length}} / ${{DATA.milestones.length}} 项`;

      const grid = document.getElementById('timeline-grid');
      if (!list.length) {{
        grid.innerHTML = '<div class="card">未找到匹配的里程碑记录，请放宽筛选条件。</div>';
        return;
      }}
      grid.innerHTML = list.map(m => {{
        const src = sourceMap[m.source_id] || {{}};
        return `
          <article class="card">
            <div class="card-head">
              <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
                <span class="badge ${{orgClass(m.org)}}">${{m.org}}</span>
                <span class="badge ${{statusClass(m.status)}}">${{m.status}}</span>
              </div>
              <span class="card-date">${{m.date}} · ${{m.id}}</span>
            </div>
            <div class="card-title">${{m.title}}</div>
            <div class="card-model">模型/系统：${{m.model}} · 领域：${{m.domain}}</div>
            <div class="card-metrics">${{m.metrics}}</div>
            <div class="card-summary">${{m.summary}}</div>
            <div class="card-caveat"><strong>局限与评议：</strong>${{m.caveats}}</div>
            <div class="card-foot">
              <span>Lean：<strong>${{m.lean}}</strong></span>
              <div style="display:flex;gap:6px;">
                <button class="btn" onclick="openFallbackModal('${{m.source_id}}', '${{m.id}}')">离线摘要</button>
                ${{src.url ? `<button class="btn btn-primary" onclick="openWithTimeout('${{src.url}}', '${{m.source_id}}')">超时保护访问 ↗</button>` : ''}}
              </div>
            </div>
          </article>
        `;
      }}).join('');
    }}

    ['tl-search', 'tl-org', 'tl-status', 'tl-lean', 'tl-sort'].forEach(id => {{
      document.getElementById(id).addEventListener('input', renderTimeline);
      document.getElementById(id).addEventListener('change', renderTimeline);
    }});
    renderTimeline();

    // Tab 2: Comparison Matrix
    document.getElementById('compare-tbody').innerHTML = DATA.comparison_matrix.map(r => `
      <tr>
        <td><strong>${{r.dimension}}</strong></td>
        <td>${{r.openai}}</td>
        <td>${{r.anthropic}}</td>
        <td style="color:var(--text-muted);">${{r.takeaway}}</td>
      </tr>
    `).join('');

    // Tab 3: Interactive Charts
    let showOpenAI = true, showAnthropic = true, showV1 = true;
    document.getElementById('toggle-openai').addEventListener('click', e => {{
      showOpenAI = !showOpenAI; e.target.classList.toggle('active', showOpenAI); renderLineChart();
    }});
    document.getElementById('toggle-anthropic').addEventListener('click', e => {{
      showAnthropic = !showAnthropic; e.target.classList.toggle('active', showAnthropic); renderLineChart();
    }});
    document.getElementById('toggle-v1').addEventListener('click', e => {{
      showV1 = !showV1; e.target.classList.toggle('active', showV1); renderLineChart();
    }});

    const tooltip = document.getElementById('chart-tooltip');
    function showTip(ev, html) {{
      tooltip.innerHTML = html;
      tooltip.style.display = 'block';
      tooltip.style.left = Math.min(window.innerWidth - 290, ev.clientX + 14) + 'px';
      tooltip.style.top = Math.max(10, ev.clientY - 24) + 'px';
    }}
    function hideTip() {{ tooltip.style.display = 'none'; }}

    function dateToNum(ym) {{
      const [y, m] = ym.split('-').map(Number);
      return y + (m - 1) / 12;
    }}

    function renderLineChart() {{
      const wrap = document.getElementById('fm-line-chart');
      const W = 940, H = 340, padL = 52, padR = 28, padT = 20, padB = 44;
      const minX = dateToNum('2024-06'), maxX = dateToNum('2026-12');
      const xScale = d => padL + ((dateToNum(d) - minX) / (maxX - minX)) * (W - padL - padR);
      const yScale = v => H - padB - (v / 100) * (H - padT - padB);

      const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
      const gridColor = isDark ? '#334155' : '#e2e8f0';
      const textColor = isDark ? '#94a3b8' : '#475569';
      const cOpenAI = isDark ? '#38bdf8' : '#0284c7';
      const cAnth = isDark ? '#fb923c' : '#ea580c';

      const pts = DATA.fm_progression.filter(p => {{
        if (!showV1 && p.ver === 'v1') return false;
        if (p.org === 'OpenAI' && !showOpenAI) return false;
        if (p.org === 'Anthropic' && !showAnthropic) return false;
        return p.org === 'OpenAI' || p.org === 'Anthropic';
      }}).sort((a, b) => a.date.localeCompare(b.date));

      const oPts = pts.filter(p => p.org === 'OpenAI');
      const aPts = pts.filter(p => p.org === 'Anthropic');

      const toPath = arr => arr.map((p, i) => `${{i === 0 ? 'M' : 'L'}}${{xScale(p.date).toFixed(1)}},${{yScale(p.score).toFixed(1)}}`).join(' ');

      const yTicks = [0, 20, 40, 60, 80, 100];
      const xTicks = ['2024-06', '2024-12', '2025-06', '2025-12', '2026-06', '2026-12'];

      let svg = `<svg viewBox="0 0 ${{W}} ${{H}}" style="width:100%;min-width:620px;height:auto;">`;
      yTicks.forEach(t => {{
        const y = yScale(t);
        svg += `<line x1="${{padL}}" y1="${{y}}" x2="${{W-padR}}" y2="${{y}}" stroke="${{gridColor}}" stroke-dasharray="3,3" />`;
        svg += `<text x="${{padL-8}}" y="${{y+4}}" text-anchor="end" font-size="11" fill="${{textColor}}">${{t}}%</text>`;
      }});
      xTicks.forEach(t => {{
        const x = xScale(t);
        svg += `<line x1="${{x}}" y1="${{padT}}" x2="${{x}}" y2="${{H-padB}}" stroke="${{gridColor}}" stroke-opacity="0.5" />`;
        svg += `<text x="${{x}}" y="${{H-padB+18}}" text-anchor="middle" font-size="11" fill="${{textColor}}">${{t}}</text>`;
      }});
      // v2 cutoff marker
      const xCut = xScale('2026-06');
      svg += `<line x1="${{xCut}}" y1="${{padT}}" x2="${{xCut}}" y2="${{H-padB}}" stroke="#8b5cf6" stroke-dasharray="5,4" stroke-width="1.5" />`;
      svg += `<text x="${{xCut+4}}" y="${{padT+12}}" font-size="10.5" fill="#8b5cf6" font-weight="600">2026-06 FrontierMath v2 修正</text>`;

      if (oPts.length > 1) svg += `<path d="${{toPath(oPts)}}" fill="none" stroke="${{cOpenAI}}" stroke-width="2.6" />`;
      if (aPts.length > 1) svg += `<path d="${{toPath(aPts)}}" fill="none" stroke="${{cAnth}}" stroke-width="2.6" />`;

      pts.forEach((p, idx) => {{
        const cx = xScale(p.date), cy = yScale(p.score);
        const col = p.org === 'OpenAI' ? cOpenAI : cAnth;
        const strokeDash = p.ver === 'v1' ? 'stroke-dasharray="2,2"' : '';
        svg += `<circle cx="${{cx}}" cy="${{cy}}" r="5.5" fill="${{col}}" stroke="#fff" stroke-width="1.5" ${{strokeDash}} style="cursor:pointer;" data-idx="${{idx}}" class="fm-pt" />`;
      }});
      svg += `</svg>`;
      wrap.innerHTML = svg;

      wrap.querySelectorAll('.fm-pt').forEach(el => {{
        const p = pts[Number(el.dataset.idx)];
        el.addEventListener('mousemove', ev => {{
          showTip(ev, `<strong>${{p.model}}</strong> (${{p.org}})<br/>日期：${{p.date}}<br/>得分：<strong>${{p.score}}%</strong><br/>口径：${{p.ver}}`);
        }});
        el.addEventListener('mouseleave', hideTip);
      }});
    }}
    renderLineChart();

    // Bar Charts
    document.getElementById('bar-fm-top').innerHTML = DATA.leaderboard_top.slice(0, 8).map(m => {{
      const col = m.org === 'OpenAI' ? 'var(--openai)' : (m.org === 'Anthropic' ? 'var(--anthropic)' : 'var(--google)');
      return `
        <div class="bar-row">
          <div style="font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;" title="${{m.model}}">${{m.model}}</div>
          <div class="bar-track">
            <div class="bar-fill" style="width:${{m.fm_t13}}%;background:${{col}};"></div>
          </div>
          <div style="font-weight:700;text-align:right;">${{m.fm_t13.toFixed(1)}}%</div>
        </div>
      `;
    }}).join('') + '<div style="font-size:0.78rem;color:var(--text-muted);margin-top:8px;">注：Tier 4 (v2) 上 GPT-6.1 Sol、GPT-6.2 Astra、Claude Fable 5.2 均已达 100.0%。</div>';

    const erdosRows = DATA.leaderboard_top.filter(m => m.fm_erdos !== null).sort((a, b) => b.fm_erdos - a.fm_erdos);
    document.getElementById('bar-fm-erdos').innerHTML = erdosRows.map(m => {{
      const col = m.org === 'OpenAI' ? 'var(--openai)' : (m.org === 'Anthropic' ? 'var(--anthropic)' : 'var(--google)');
      const pct = Math.min(100, (m.fm_erdos / 15) * 100);
      return `
        <div class="bar-row">
          <div style="font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${{m.model}}</div>
          <div class="bar-track">
            <div class="bar-fill" style="width:${{pct}}%;background:${{col}};"></div>
          </div>
          <div style="font-weight:700;text-align:right;">${{m.fm_erdos.toFixed(1)}}%</div>
        </div>
      `;
    }}).join('') + '<div style="font-size:0.78rem;color:var(--text-muted);margin-top:8px;">比例尺上限 15%（68 道 2026 年 8 月仍开放的 Erdős 难题，满分 100%）。</div>';

    document.getElementById('fp-tbody').innerHTML = DATA.first_proof_batch3.map(r => `
      <tr>
        <td><strong>${{r.system}}</strong></td>
        <td>${{r.provider}}</td>
        <td><strong>${{r.solved}} / ${{r.total}}</strong></td>
        <td>${{r.avg_score.toFixed(2)}}</td>
        <td>$${{r.cost_usd.toLocaleString()}}</td>
        <td>${{r.web_search}}</td>
      </tr>
    `).join('');

    // Tab 4: Conjectures
    let cjStatus = 'all';
    function renderConjectures() {{
      const q = document.getElementById('cj-search').value.trim().toLowerCase();
      const rows = DATA.conjectures.filter(c => {{
        if (cjStatus !== 'all' && c.status !== cjStatus) return false;
        if (q && !(c.problem + ' ' + c.org + ' ' + c.notes + ' ' + c.result_type).toLowerCase().includes(q)) return false;
        return true;
      }});
      document.getElementById('cj-tbody').innerHTML = rows.map(c => `
        <tr>
          <td><strong>${{c.problem}}</strong></td>
          <td>${{c.age}}</td>
          <td>${{c.org}}</td>
          <td style="white-space:nowrap;">${{c.date}}</td>
          <td>${{c.result_type}}</td>
          <td>${{c.lean_verified}}</td>
          <td><span class="badge ${{statusClass(c.status)}}">${{c.status}}</span></td>
          <td>${{c.notes}}</td>
        </tr>
      `).join('') || '<tr><td colspan="8">无匹配记录</td></tr>';
    }}
    document.getElementById('cj-search').addEventListener('input', renderConjectures);
    document.querySelectorAll('#cj-chips .chip').forEach(ch => {{
      ch.addEventListener('click', () => {{
        document.querySelectorAll('#cj-chips .chip').forEach(x => x.classList.remove('active'));
        ch.classList.add('active');
        cjStatus = ch.dataset.st;
        renderConjectures();
      }});
    }});
    renderConjectures();

    // Tab 5: Sources & Client-side Timeout Mechanism
    const timeoutSlider = document.getElementById('timeout-slider');
    const timeoutVal = document.getElementById('timeout-val');
    timeoutSlider.addEventListener('input', () => {{ timeoutVal.textContent = timeoutSlider.value; }});

    document.getElementById('server-check-meta').textContent =
      `构建期服务端核验时间：${{DATA.source_data.checked_at_utc}} | 阈值：${{DATA.source_data.timeout_sec}}s | 直连可达 ${{srcSummary.reachable}}，反爬受限 ${{srcSummary.restricted}}，超时 0`;

    function serverBadge(s) {{
      if (s.status === 'reachable') return `<span class="badge st-verified-lean">可达 ${{s.http_code}} (${{s.latency_ms}}ms)</span>`;
      if (s.status === 'restricted') return `<span class="badge st-partial">反爬受限 ${{s.http_code}} (${{s.latency_ms}}ms)</span>`;
      if (s.status === 'timeout') return `<span class="badge st-unverified">超时 (&gt;${{s.timeout_sec}}s)</span>`;
      return `<span class="badge st-unverified">${{s.status}}</span>`;
    }}

    document.getElementById('src-tbody').innerHTML = (DATA.source_data.sources || []).map(s => `
      <tr>
        <td><strong>${{s.id}}</strong></td>
        <td><span class="badge ${{orgClass(s.org)}}">${{s.org}}</span></td>
        <td>
          <div style="font-weight:600;">${{s.title}}</div>
          <a href="${{s.url}}" target="_blank" rel="noopener noreferrer" style="font-size:0.78rem;word-break:break-all;">${{s.url}}</a>
        </td>
        <td style="white-space:nowrap;">${{s.date}}</td>
        <td>${{serverBadge(s)}}</td>
        <td id="probe-${{s.id}}"><span style="font-size:0.8rem;color:var(--text-muted);">未探测</span></td>
        <td style="white-space:nowrap;">
          <button class="btn" onclick="probeOne('${{s.id}}')">超时探测</button>
          <button class="btn" onclick="openFallbackModal('${{s.id}}')">摘要</button>
        </td>
      </tr>
    `).join('');

    async function probeUrlWithTimeout(url, timeoutSec) {{
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), timeoutSec * 1000);
      const t0 = performance.now();
      try {{
        // no-cors allows detecting network reachability vs timeout/DNS failure from browser
        await fetch(url, {{ mode: 'no-cors', cache: 'no-store', signal: controller.signal }});
        clearTimeout(timer);
        return {{ ok: true, ms: Math.round(performance.now() - t0), reason: '网络可达 (响应正常)' }};
      }} catch (err) {{
        clearTimeout(timer);
        const ms = Math.round(performance.now() - t0);
        if (err && err.name === 'AbortError') {{
          return {{ ok: false, timeout: true, ms, reason: `超时已中止 (>${{timeoutSec}}s)` }};
        }}
        return {{ ok: false, timeout: false, ms, reason: '网络不可达 / 被拦截' }};
      }}
    }}

    window.probeOne = async function(srcId) {{
      const s = sourceMap[srcId];
      if (!s) return;
      const cell = document.getElementById('probe-' + srcId);
      const sec = Number(timeoutSlider.value) || 5;
      cell.innerHTML = `<span class="badge st-benchmark">探测中 (限时 ${{sec}}s)...</span>`;
      const res = await probeUrlWithTimeout(s.url, sec);
      if (res.ok) {{
        cell.innerHTML = `<span class="badge st-verified-lean">可达 (${{res.ms}}ms)</span>`;
      }} else if (res.timeout) {{
        cell.innerHTML = `<span class="badge st-unverified">${{res.reason}}</span>`;
      }} else {{
        cell.innerHTML = `<span class="badge st-partial">${{res.reason}} (${{res.ms}}ms)</span>`;
      }}
    }};

    document.getElementById('btn-check-all').addEventListener('click', async () => {{
      const ids = (DATA.source_data.sources || []).map(s => s.id);
      const batchSize = 5;
      for (let i = 0; i < ids.length; i += batchSize) {{
        await Promise.all(ids.slice(i, i + batchSize).map(id => window.probeOne(id)));
      }}
    }});

    window.openWithTimeout = async function(url, srcId) {{
      const sec = Number(timeoutSlider.value) || 5;
      const res = await probeUrlWithTimeout(url, sec);
      if (res.ok) {{
        window.open(url, '_blank', 'noopener,noreferrer');
      }} else {{
        openFallbackModal(srcId, null, `目标页面在 ${{sec}} 秒内未能响应（${{res.reason}}），已自动为您切换至离线摘要视图，您也可点击下方按钮强行尝试新标签打开。`);
      }}
    }};

    // Modal
    const backdrop = document.getElementById('modal-backdrop');
    document.getElementById('modal-close').addEventListener('click', () => backdrop.classList.remove('open'));
    backdrop.addEventListener('click', e => {{ if (e.target === backdrop) backdrop.classList.remove('open'); }});

    window.openFallbackModal = function(srcId, milestoneId = null, warningText = '') {{
      const s = sourceMap[srcId] || {{}};
      const related = milestoneId
        ? DATA.milestones.filter(m => m.id === milestoneId)
        : DATA.milestones.filter(m => m.source_id === srcId);
      document.getElementById('modal-title').textContent = s.title || '离线来源摘要';
      document.getElementById('modal-meta').textContent = `来源ID：${{s.id || '-'}} · 机构：${{s.org || '-'}} · 日期：${{s.date || '-'}} · 构建期状态：${{s.status || '-'}}`;
      let bodyHtml = '';
      if (warningText) {{
        bodyHtml += `<div style="padding:10px 12px;border-radius:8px;background:#fee2e2;color:#991b1b;font-weight:600;">${{warningText}}</div>`;
      }}
      if (related.length) {{
        bodyHtml += related.map(m => `
          <div style="padding:12px;border-radius:8px;background:var(--surface-alt);border:1px solid var(--border);">
            <div style="font-weight:700;margin-bottom:4px;">${{m.title}} (${{m.date}})</div>
            <div style="margin-bottom:6px;">${{m.summary}}</div>
            <div style="font-size:0.82rem;color:var(--text-muted);"><strong>量化指标：</strong>${{m.metrics}}</div>
            <div style="font-size:0.82rem;color:var(--text-muted);margin-top:4px;"><strong>评议与局限：</strong>${{m.caveats}}</div>
          </div>
        `).join('');
      }} else {{
        bodyHtml += `<p>该来源用于支撑本报告的基准榜单与背景交叉核验。</p>`;
      }}
      if (s.url) {{
        bodyHtml += `<div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-top:6px;">
          <a class="btn btn-primary" href="${{s.url}}" target="_blank" rel="noopener noreferrer">在新标签页直接打开原链接 ↗</a>
          <span style="font-size:0.78rem;color:var(--text-muted);word-break:break-all;">${{s.url}}</span>
        </div>`;
      }}
      document.getElementById('modal-body').innerHTML = bodyHtml;
      backdrop.classList.add('open');
    }};
  </script>
</body>
</html>
"""

    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Generated interactive HTML: {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
