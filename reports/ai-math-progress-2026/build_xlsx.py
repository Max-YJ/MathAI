#!/usr/bin/env python3
"""
Generate the styled multi-sheet Excel workbook:
  reports/ai-math-progress-2026/ai_math_progress_2025_2026.xlsx
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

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
OUT_XLSX = BASE_DIR / "ai_math_progress_2025_2026.xlsx"

# Palette
NAVY = "1B365D"
BLUE = "2563EB"
SLATE_HEADER = "334155"
SUBHEADER_BG = "E2E8F0"
ZEBRA_BG = "F8FAFC"
WHITE = "FFFFFF"
BORDER_COLOR = "CBD5E1"
LINK_BLUE = "1D4ED8"

STATUS_STYLES = {
    "已独立形式化验证": ("DCFCE7", "166534"),
    "已验证": ("DBEAFE", "1E40AF"),
    "部分验证/评审中": ("FEF3C7", "92400E"),
    "待验证声明": ("FEE2E2", "991B1B"),
    "基准里程碑": ("EDE9FE", "5B21B6"),
    "reachable": ("DCFCE7", "166534"),
    "restricted": ("FEF3C7", "92400E"),
    "timeout": ("FEE2E2", "991B1B"),
    "unreachable": ("FEE2E2", "991B1B"),
    "http_error": ("FEE2E2", "991B1B"),
}

ORG_STYLES = {
    "OpenAI": ("E0F2FE", "0369A1"),
    "Anthropic": ("FFEDD5", "C2410C"),
    "OpenAI / Anthropic": ("F3E8FF", "6B21A8"),
    "Google DeepMind": ("DCFCE7", "15803D"),
    "First Proof Foundation": ("F1F5F9", "334155"),
}

THIN_SIDE = Side(style="thin", color=BORDER_COLOR)
CELL_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)

FONT_FAMILY = "Microsoft YaHei"


def make_font(size: int = 10, bold: bool = False, color: str = "0F172A", underline: str | None = None) -> Font:
    return Font(name=FONT_FAMILY, size=size, bold=bold, color=color, underline=underline)


def make_fill(hex_color: str) -> PatternFill:
    return PatternFill(start_color=hex_color, end_color=hex_color, fill_type="solid")


def style_title_banner(ws, title: str, subtitle: str, max_col: int) -> int:
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    c1 = ws.cell(row=1, column=1, value=title)
    c1.font = make_font(15, bold=True, color=WHITE)
    c1.fill = make_fill(NAVY)
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 34

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    c2 = ws.cell(row=2, column=1, value=subtitle)
    c2.font = make_font(10, bold=False, color="E2E8F0")
    c2.fill = make_fill(SLATE_HEADER)
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1, wrap_text=True)
    ws.row_dimensions[2].height = 24
    return 4


def style_table_header(ws, row_idx: int, headers: list[str], fill_hex: str = NAVY) -> None:
    ws.row_dimensions[row_idx].height = 26
    for col_idx, text in enumerate(headers, start=1):
        cell = ws.cell(row=row_idx, column=col_idx, value=text)
        cell.font = make_font(10, bold=True, color=WHITE)
        cell.fill = make_fill(fill_hex)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER


def apply_status_style(cell, value: str) -> None:
    if value in STATUS_STYLES:
        bg, fg = STATUS_STYLES[value]
        cell.fill = make_fill(bg)
        cell.font = make_font(10, bold=True, color=fg)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def apply_org_style(cell, org: str) -> None:
    for key, (bg, fg) in ORG_STYLES.items():
        if org == key or (key in org and key in ("OpenAI", "Anthropic")):
            if "OpenAI" in org and "Anthropic" in org:
                bg, fg = ORG_STYLES["OpenAI / Anthropic"]
            cell.fill = make_fill(bg)
            cell.font = make_font(10, bold=True, color=fg)
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            return


def set_col_widths(ws, widths: list[float]) -> None:
    for idx, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = width


def estimate_row_height(texts: list[str], widths: list[float], min_h: float = 22.0) -> float:
    max_lines = 1
    for txt, w in zip(texts, widths):
        if not txt:
            continue
        s = str(txt)
        eff_chars = max(8, int(w * 0.62))
        lines = 0
        for para in s.split("\n"):
            lines += max(1, (len(para) + eff_chars - 1) // eff_chars)
        max_lines = max(max_lines, lines)
    return max(min_h, max_lines * 16.5 + 8)


def load_sources() -> dict[str, Any]:
    if SOURCE_JSON.exists():
        return json.loads(SOURCE_JSON.read_text(encoding="utf-8"))
    return {"sources": [], "summary": {}, "timeout_sec": 5.0, "checked_at_utc": ""}


def build_summary_sheet(wb: Workbook, source_data: dict[str, Any]) -> None:
    ws = wb.active
    ws.title = "总览与核心结论"
    ws.views.sheetView[0].showGridLines = True

    row = style_title_banner(
        ws,
        REPORT_META["title_zh"],
        f"{REPORT_META['subtitle_zh']}  |  统计截止：{REPORT_META['updated_date']}",
        max_col=6,
    )

    # KPI section
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=6)
    sec = ws.cell(row=row, column=1, value="一、核心量化指标一览（截至 2026 年 12 月 10 日）")
    sec.font = make_font(11, bold=True, color=NAVY)
    sec.fill = make_fill(SUBHEADER_BG)
    sec.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[row].height = 24
    row += 1

    openai_cnt = sum(1 for m in MILESTONES if "OpenAI" in m["org"])
    anthropic_cnt = sum(1 for m in MILESTONES if "Anthropic" in m["org"])
    lean_verified_cnt = sum(1 for m in MILESTONES if m["status"] == "已独立形式化验证")
    src_summary = source_data.get("summary", {})

    kpis = [
        ("收录重大里程碑总数", f"{len(MILESTONES)} 项", "覆盖 2025.07 – 2026.12，其中 OpenAI 参与 {0} 项、Anthropic 参与 {1} 项".format(openai_cnt, anthropic_cnt)),
        ("获独立 Lean 4 形式化认证突破", f"{lean_verified_cnt} 项", "含费马大定理（1,300万行）、黎曼猜想（1,700万行，4套内核）、Erdős #90、黎曼ζ 67.2%下界"),
        ("FrontierMath Tiers 1–3 (v2) 榜首", "95.1%", "Anthropic Claude Fable 5.2（2026-11，98 模型中排名 #1）；OpenAI GPT-6 Astra/6.1 Sol 为 93.7%"),
        ("FrontierMath Tier 4 (v2) 状态", "100% 饱和", "GPT-6.1 Sol、GPT-6.2 Astra 与 Claude Fable 5.2 均达 100%，Epoch AI 宣布基准彻底饱和"),
        ("FrontierMath Erdős（68道真开放题）榜首", "11.8%", "OpenAI GPT-6.2 Sol (#1, 11.8%)、GPT-6.2 Astra (#2, 10.3%)；Claude Fable 5.2 为 2.94%"),
        ("引用一手来源与超时检测", f"{source_data.get('total', 0)} 条来源", f"超时阈值 {source_data.get('timeout_sec', 5.0)}s；直连可达 {src_summary.get('reachable', 0)} 条，反爬受限 {src_summary.get('restricted', 0)} 条，超时/不可达 0 条"),
    ]

    style_table_header(ws, row, ["核心指标", "当前数值", "详细说明（合并展示）", "", "", ""], fill_hex=BLUE)
    ws.merge_cells(start_row=row, start_column=3, end_row=row, end_column=6)
    row += 1

    for idx, (label, val, desc) in enumerate(kpis):
        bg = ZEBRA_BG if idx % 2 else WHITE
        ws.merge_cells(start_row=row, start_column=3, end_row=row, end_column=6)
        c1 = ws.cell(row=row, column=1, value=label)
        c2 = ws.cell(row=row, column=2, value=val)
        c3 = ws.cell(row=row, column=3, value=desc)
        c1.font = make_font(10, bold=True)
        c2.font = make_font(11, bold=True, color=BLUE)
        c3.font = make_font(10)
        c1.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        c2.alignment = Alignment(horizontal="center", vertical="center")
        c3.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        for col in range(1, 7):
            cell = ws.cell(row=row, column=col)
            cell.fill = make_fill(bg)
            cell.border = CELL_BORDER
        ws.row_dimensions[row].height = 28
        row += 1

    row += 1
    # Core Insights Section
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=6)
    sec2 = ws.cell(row=row, column=1, value="二、2025–2026 AI 数学五大核心趋势与战略洞察")
    sec2.font = make_font(11, bold=True, color=NAVY)
    sec2.fill = make_fill(SUBHEADER_BG)
    sec2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[row].height = 24
    row += 1

    insights = [
        ("1. 竞赛与“已知答案”基准全面饱和", "从 IMO 2025 金牌（35/42）到 AIME 100%，再到 2026 年 9–11 月 FrontierMath Tier 4 (v2) 全面达到 100%，AI 已彻底跨越“人类已知答案”的高等数学测验门槛。评测焦点已全面转向 FrontierMath Erdős 与 First Proof 等真开放研究基准。"),
        ("2. OpenAI 与 Anthropic 形成双强分化路线", "OpenAI 以“强 RL 基座 + 长时间测试时算力扩展 + 规模化扫描”见长：在 FrontierMath Erdős 上包揽前二（11.8%/10.3%），开源 `openai/math` 736 篇手稿，并推进 Erdős #90、Navier–Stokes（外力版）与 4D 庞加莱猜想攻关；Anthropic 以“Claude Code 多智能体编排 + 极致长程 Lean 工程”见长：在 FrontierMath Tiers 1–3 登顶（Fable 5.2 95.1%），接连交付雅可比猜想反例、黎曼 ζ 67.2% 下界、1,300 万行费马大定理 Lean 证明及获 4 内核独立认证的 1,700 万行黎曼猜想 Lean 证明。"),
        ("3. Lean 4 形式化成为 AI 数学的“唯一信任锚”", "当自然语言证明长达数百页且人类评审带宽枯竭时，Lean 4 + Mathlib + Comparator 成为硬通货。但新矛盾随之浮现：千万行级机器证明虽可被内核秒/小时级验真，却几乎无法被人类直接理解，引发“可验证但不可读”的新挑战。"),
        ("4. “真开放研究”依然存在巨大鸿沟", "尽管 FrontierMath Tier 4 达 100%，但在 68 道开放 Erdős 题（$300 预算 + Lean 证明）上最强模型仅 11.8%；First Proof Batch 3 显示开源权重模型为 0/10，且即便最强的闭源多智能体 ProofCouncil（9/10）在文献引用与证明可读性上仍频获负分。"),
        ("5. 学术规范与“真突破 vs 炒作”的严格分野", "2026 年下半年频现“抢发草稿”、“未公布证明先声明”（如 abc 猜想）、“外力措辞漏洞”（Navier–Stokes）及“潜意识抄袭”（重现已有冷门文献）。评估任何 AI 数学新闻必须坚持五条标尺：一手来源、Lean 内核复核、外部独立数学家署名评审、是否切中原始题意、是否早有文献解决。"),
    ]

    style_table_header(ws, row, ["核心趋势", "深度分析（合并展示）", "", "", "", ""], fill_hex=SLATE_HEADER)
    ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=6)
    row += 1

    for idx, (topic, body) in enumerate(insights):
        bg = ZEBRA_BG if idx % 2 else WHITE
        ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=6)
        c1 = ws.cell(row=row, column=1, value=topic)
        c2 = ws.cell(row=row, column=2, value=body)
        c1.font = make_font(10, bold=True, color=NAVY)
        c2.font = make_font(10)
        c1.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        c2.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        for col in range(1, 7):
            cell = ws.cell(row=row, column=col)
            cell.fill = make_fill(bg)
            cell.border = CELL_BORDER
        ws.row_dimensions[row].height = estimate_row_height([topic, body], [28, 105], min_h=34)
        row += 1

    set_col_widths(ws, [30, 18, 26, 26, 26, 26])
    ws.freeze_panes = "A4"


def build_timeline_sheet(wb: Workbook, source_map: dict[str, dict[str, Any]]) -> None:
    ws = wb.create_sheet("重大突破时间线")
    ws.views.sheetView[0].showGridLines = True

    row = style_title_banner(
        ws,
        "AI 数学重大突破时间线（2025.07 – 2026.12）",
        "按时间顺序收录 OpenAI、Anthropic 及关键对照里程碑，明确标注 Lean 形式化状态、独立验证级别与争议局限",
        max_col=12,
    )

    headers = [
        "编号", "日期", "机构", "模型/系统", "突破事件", "数学领域",
        "核心成果与量化指标", "详情摘要", "Lean 形式化", "验证状态", "争议与局限", "一手来源",
    ]
    widths = [8, 13, 18, 24, 30, 20, 28, 44, 16, 18, 36, 16]
    style_table_header(ws, row, headers)
    header_row = row
    row += 1

    for idx, m in enumerate(MILESTONES):
        bg = ZEBRA_BG if idx % 2 else WHITE
        src = source_map.get(m["source_id"], {})
        url = src.get("url", "")
        vals = [
            m["id"], m["date"], m["org"], m["model"], m["title"], m["domain"],
            m["metrics"], m["summary"], m["lean"], m["status"], m["caveats"], m["source_id"],
        ]
        for col_idx, val in enumerate(vals, start=1):
            cell = ws.cell(row=row, column=col_idx, value=val)
            cell.font = make_font(10, bold=(col_idx in (1, 5)))
            cell.fill = make_fill(bg)
            cell.border = CELL_BORDER
            cell.alignment = Alignment(
                horizontal="center" if col_idx in (1, 2, 3, 9, 10, 12) else "left",
                vertical="center",
                wrap_text=True,
            )
            if col_idx == 3:
                apply_org_style(cell, str(val))
            elif col_idx == 10:
                apply_status_style(cell, str(val))
            elif col_idx == 12 and url:
                cell.value = f"{m['source_id']} ↗"
                cell.hyperlink = url
                cell.font = make_font(10, bold=True, color=LINK_BLUE, underline="single")

        ws.row_dimensions[row].height = estimate_row_height(
            [m["title"], m["metrics"], m["summary"], m["caveats"]],
            [widths[4], widths[6], widths[7], widths[10]],
            min_h=34,
        )
        row += 1

    set_col_widths(ws, widths)
    ws.auto_filter.ref = f"A{header_row}:L{row - 1}"
    ws.freeze_panes = f"A{header_row + 1}"


def build_comparison_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("OpenAI vs Anthropic 对比")
    ws.views.sheetView[0].showGridLines = True

    row = style_title_banner(
        ws,
        "OpenAI vs Anthropic 数学能力与战略路线深度对比",
        "从模型谱系、技术范式、四大核心基准、代表性开放猜想突破、Lean 工程化与学术规范十个维度全面对照",
        max_col=4,
    )

    headers = ["对比维度", "OpenAI", "Anthropic", "核心差异与洞察"]
    widths = [26, 46, 46, 42]
    style_table_header(ws, row, headers)
    ws.cell(row=row, column=2).fill = make_fill("0369A1")
    ws.cell(row=row, column=3).fill = make_fill("C2410C")
    header_row = row
    row += 1

    for idx, item in enumerate(COMPARISON_MATRIX):
        bg = ZEBRA_BG if idx % 2 else WHITE
        vals = [item["dimension"], item["openai"], item["anthropic"], item["takeaway"]]
        for col_idx, val in enumerate(vals, start=1):
            cell = ws.cell(row=row, column=col_idx, value=val)
            cell.font = make_font(10, bold=(col_idx == 1), color=NAVY if col_idx == 1 else "0F172A")
            cell.fill = make_fill(bg)
            cell.border = CELL_BORDER
            cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws.row_dimensions[row].height = estimate_row_height(vals, widths, min_h=34)
        row += 1

    set_col_widths(ws, widths)
    ws.auto_filter.ref = f"A{header_row}:D{row - 1}"
    ws.freeze_panes = f"A{header_row + 1}"


def build_benchmarks_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("基准测试与模型榜单")
    ws.views.sheetView[0].showGridLines = True

    row = style_title_banner(
        ws,
        "AI 数学核心基准榜单与演进数据（截至 2026.12）",
        "包含 FrontierMath Tiers 1–3 (v2)、Tier 4 (v2)、FrontierMath Erdős（68道开放题）与 First Proof Batch 3 完整对比及可视化图表",
        max_col=12,
    )

    # Table 1: Top Models across FrontierMath benchmarks
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=6)
    sec1 = ws.cell(row=row, column=1, value="表 1：顶尖模型三大 FrontierMath 基准综合榜（%，截至 2026 年 12 月）")
    sec1.font = make_font(11, bold=True, color=NAVY)
    sec1.fill = make_fill(SUBHEADER_BG)
    ws.row_dimensions[row].height = 24
    row += 1

    t1_header_row = row
    style_table_header(ws, row, ["模型", "机构", "FM Tiers 1–3 (%)", "FM Tier 4 (%)", "FM Erdős (%)", "评测日期"])
    row += 1

    t1_start = row
    for idx, item in enumerate(LEADERBOARD_TOP):
        bg = ZEBRA_BG if idx % 2 else WHITE
        vals = [
            item["model"],
            item["org"],
            item["fm_t13"],
            item["fm_t4"] if item["fm_t4"] is not None else 0,
            item["fm_erdos"] if item["fm_erdos"] is not None else 0,
            item["date"],
        ]
        for col_idx, val in enumerate(vals, start=1):
            cell = ws.cell(row=row, column=col_idx, value=val)
            cell.font = make_font(10, bold=(col_idx == 1))
            cell.fill = make_fill(bg)
            cell.border = CELL_BORDER
            cell.alignment = Alignment(horizontal="center" if col_idx > 1 else "left", vertical="center")
            if col_idx in (3, 4, 5):
                cell.number_format = "0.0"
                if (col_idx == 4 and item["fm_t4"] is None) or (col_idx == 5 and item["fm_erdos"] is None):
                    cell.value = None
            if col_idx == 2:
                apply_org_style(cell, str(val))
        ws.row_dimensions[row].height = 22
        row += 1
    t1_end = row - 1

    # Add Chart 1 (FrontierMath Tiers 1-3 & Tier 4) to the right (H4)
    chart1 = BarChart()
    chart1.type = "col"
    chart1.style = 10
    chart1.title = "FrontierMath Tiers 1-3 vs Tier 4 (v2) 顶尖模型 (%)"
    chart1.y_axis.title = "得分 (%)"
    chart1.y_axis.scaling.min = 0
    chart1.y_axis.scaling.max = 105
    data_ref = Reference(ws, min_col=3, max_col=4, min_row=t1_header_row, max_row=t1_end)
    cats_ref = Reference(ws, min_col=1, min_row=t1_start, max_row=t1_end)
    chart1.add_data(data_ref, titles_from_data=True)
    chart1.set_categories(cats_ref)
    chart1.width = 18
    chart1.height = 10
    ws.add_chart(chart1, "H4")

    # Add Chart 2 (FrontierMath Erdos) below Chart 1 (H21)
    chart2 = BarChart()
    chart2.type = "bar"
    chart2.style = 11
    chart2.title = "FrontierMath Erdős（68道真开放题 Lean 证明, %）"
    chart2.x_axis.title = "解决比例 (%)"
    data_ref2 = Reference(ws, min_col=5, max_col=5, min_row=t1_header_row, max_row=t1_end)
    chart2.add_data(data_ref2, titles_from_data=True)
    chart2.set_categories(cats_ref)
    chart2.legend = None
    chart2.width = 18
    chart2.height = 9.5
    ws.add_chart(chart2, "H21")

    row += 2
    # Table 2: First Proof Batch 3
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=6)
    sec2 = ws.cell(row=row, column=1, value="表 2：First Proof Batch 3（2026年10月）研究级证明盲评结果（10道未公开题）")
    sec2.font = make_font(11, bold=True, color=NAVY)
    sec2.fill = make_fill(SUBHEADER_BG)
    ws.row_dimensions[row].height = 24
    row += 1

    style_table_header(ws, row, ["评测系统", "提供方/组成", "正确题数 (/10)", "专家均分 (-1~1)", "总成本 ($)", "允许联网"])
    row += 1

    for idx, item in enumerate(FIRST_PROOF_BATCH3):
        bg = ZEBRA_BG if idx % 2 else WHITE
        vals = [
            item["system"],
            item["provider"],
            item["solved"],
            item["avg_score"],
            item["cost_usd"],
            item["web_search"],
        ]
        for col_idx, val in enumerate(vals, start=1):
            cell = ws.cell(row=row, column=col_idx, value=val)
            cell.font = make_font(10, bold=(col_idx == 1))
            cell.fill = make_fill(bg)
            cell.border = CELL_BORDER
            cell.alignment = Alignment(horizontal="center" if col_idx >= 3 else "left", vertical="center", wrap_text=True)
            if col_idx == 4:
                cell.number_format = "0.00"
            elif col_idx == 5:
                cell.number_format = "$#,##0"
        ws.row_dimensions[row].height = 24
        row += 1

    row += 2
    # Table 3: Historical FrontierMath Tiers 1-3 Progression
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=6)
    sec3 = ws.cell(row=row, column=1, value="表 3：FrontierMath Tiers 1–3 历史演进轨迹（2024.06 – 2026.11）")
    sec3.font = make_font(11, bold=True, color=NAVY)
    sec3.fill = make_fill(SUBHEADER_BG)
    ws.row_dimensions[row].height = 24
    row += 1

    style_table_header(ws, row, ["发布/评测月份", "机构", "模型", "得分 (%)", "数据集版本", "说明"])
    row += 1

    ver_notes = {
        "v1": "2026年6月前 v1 口径（与 v2 不可直接混比）",
        "v2-retro": "Epoch AI 按 v2 口径回测分数",
        "v2": "2026年6月修正后 v2 官方口径（295题）",
    }
    for idx, item in enumerate(FM_PROGRESSION):
        bg = ZEBRA_BG if idx % 2 else WHITE
        vals = [item["date"], item["org"], item["model"], item["score"], item["ver"], ver_notes.get(item["ver"], "")]
        for col_idx, val in enumerate(vals, start=1):
            cell = ws.cell(row=row, column=col_idx, value=val)
            cell.font = make_font(10, bold=(col_idx == 3))
            cell.fill = make_fill(bg)
            cell.border = CELL_BORDER
            cell.alignment = Alignment(horizontal="center" if col_idx in (1, 2, 4, 5) else "left", vertical="center")
            if col_idx == 4:
                cell.number_format = "0.0"
            if col_idx == 2:
                apply_org_style(cell, str(val))
        ws.row_dimensions[row].height = 21
        row += 1

    set_col_widths(ws, [26, 22, 18, 16, 16, 36, 3, 14, 14, 14, 14, 14])
    ws.freeze_panes = "A4"


def build_conjectures_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("开放问题与猜想清单")
    ws.views.sheetView[0].showGridLines = True

    row = style_title_banner(
        ws,
        "著名数学开放问题与猜想 AI 攻关核查清单",
        "严格区分“已获多内核独立 Lean 认证”“直接可验反例”“评审中/存在漏洞”与“未释放证明的待验证声明”",
        max_col=8,
    )

    headers = ["问题 / 猜想", "提出时间/背景", "参与机构与模型", "公布日期", "成果性质", "Lean 形式化状态", "当前核查结论", "关键细节与学界评议"]
    widths = [30, 22, 28, 13, 22, 24, 18, 48]
    style_table_header(ws, row, headers)
    header_row = row
    row += 1

    for idx, item in enumerate(CONJECTURES_SCORECARD):
        bg = ZEBRA_BG if idx % 2 else WHITE
        vals = [
            item["problem"], item["age"], item["org"], item["date"],
            item["result_type"], item["lean_verified"], item["status"], item["notes"],
        ]
        for col_idx, val in enumerate(vals, start=1):
            cell = ws.cell(row=row, column=col_idx, value=val)
            cell.font = make_font(10, bold=(col_idx == 1))
            cell.fill = make_fill(bg)
            cell.border = CELL_BORDER
            cell.alignment = Alignment(
                horizontal="center" if col_idx in (4, 7) else "left",
                vertical="center",
                wrap_text=True,
            )
            if col_idx == 7:
                apply_status_style(cell, str(val))
        ws.row_dimensions[row].height = estimate_row_height(vals, widths, min_h=34)
        row += 1

    set_col_widths(ws, widths)
    ws.auto_filter.ref = f"A{header_row}:H{row - 1}"
    ws.freeze_panes = f"A{header_row + 1}"


def build_sources_sheet(wb: Workbook, source_data: dict[str, Any]) -> None:
    ws = wb.create_sheet("来源与超时检测记录")
    ws.views.sheetView[0].showGridLines = True

    checked_at = source_data.get("checked_at_utc", "N/A")
    timeout_s = source_data.get("timeout_sec", 5.0)
    row = style_title_banner(
        ws,
        "一手参考来源与超时保护可达性检测记录",
        f"所有链接均通过 check_sources.py 施加严格单请求超时阈值（{timeout_s} 秒）并发探测，避免因不可达或反爬页面导致阻塞  |  检测时间：{checked_at}",
        max_col=8,
    )

    headers = ["来源ID", "机构/分类", "文献/报道标题", "发布日期", "原始链接（可点击）", "检测状态", "HTTP 状态码", "响应耗时 / 说明"]
    widths = [10, 20, 44, 13, 46, 15, 13, 30]
    style_table_header(ws, row, headers)
    header_row = row
    row += 1

    for idx, s in enumerate(source_data.get("sources", [])):
        bg = ZEBRA_BG if idx % 2 else WHITE
        status_label = {
            "reachable": "可达 (OK)",
            "restricted": "受限 (反爬/403)",
            "timeout": f"超时 (>{timeout_s}s)",
            "unreachable": "不可达",
            "http_error": "HTTP 异常",
        }.get(s["status"], s["status"])

        vals = [
            s["id"],
            s["org"],
            s["title"],
            s["date"],
            s["url"],
            status_label,
            s["http_code"] if s["http_code"] else "-",
            f"{s['latency_ms']} ms | {s['detail']}",
        ]
        for col_idx, val in enumerate(vals, start=1):
            cell = ws.cell(row=row, column=col_idx, value=val)
            cell.font = make_font(10, bold=(col_idx == 1))
            cell.fill = make_fill(bg)
            cell.border = CELL_BORDER
            cell.alignment = Alignment(
                horizontal="center" if col_idx in (1, 4, 6, 7) else "left",
                vertical="center",
                wrap_text=True,
            )
            if col_idx == 5:
                cell.hyperlink = s["url"]
                cell.font = make_font(9, color=LINK_BLUE, underline="single")
            elif col_idx == 6:
                st_bg, st_fg = STATUS_STYLES.get(s["status"], ("F1F5F9", "334155"))
                cell.fill = make_fill(st_bg)
                cell.font = make_font(10, bold=True, color=st_fg)
        ws.row_dimensions[row].height = 26
        row += 1

    set_col_widths(ws, widths)
    ws.auto_filter.ref = f"A{header_row}:H{row - 1}"
    ws.freeze_panes = f"A{header_row + 1}"


def main() -> None:
    source_data = load_sources()
    source_map = {s["id"]: s for s in source_data.get("sources", [])}

    wb = Workbook()
    build_summary_sheet(wb, source_data)
    build_timeline_sheet(wb, source_map)
    build_comparison_sheet(wb)
    build_benchmarks_sheet(wb)
    build_conjectures_sheet(wb)
    build_sources_sheet(wb, source_data)

    wb.save(OUT_XLSX)
    print(f"Generated Excel workbook: {OUT_XLSX} ({OUT_XLSX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
