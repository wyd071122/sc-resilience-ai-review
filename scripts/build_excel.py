import json
import math
import pathlib
import sys
from collections import Counter

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA = BASE / "data"
OUT = BASE / "outputs"
sys.path.insert(0, str(BASE / "scripts"))
from synthesis_data import SYNTHESIS_ROWS, FRESHMAN_RQS


def estimate_row_height(texts_and_widths: list[tuple[str, float]], base_line_pt: float = 14.5) -> float:
    max_lines = 1
    for txt, col_w in texts_and_widths:
        if not txt:
            continue
        effective_chars = max(8, col_w * 0.85)
        lines = 0
        for para in str(txt).split("\n"):
            # Chinese chars count ~1.7x narrow width roughly; approximate safely
            weighted_len = sum(1.75 if ord(ch) > 127 else 1.0 for ch in para)
            lines += max(1, math.ceil(weighted_len / effective_chars))
        max_lines = max(max_lines, lines)
    return min(409, max(24, max_lines * base_line_pt + 10))


def main():
    papers = json.load(open(DATA / "papers_50_coded.json", encoding="utf-8"))
    prisma = json.load(open(DATA / "prisma_stats.json", encoding="utf-8"))

    wb = openpyxl.Workbook()

    NAVY = "1B365D"
    SUB_NAVY = "2C5282"
    ALT_FILL = "F7FAFC"
    ACCENT_FILL = "EBF4FF"
    BORDER_GRAY = "CBD5E1"

    thin_side = Side(style="thin", color=BORDER_GRAY)
    cell_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    header_font = Font(name="Microsoft YaHei", size=10, bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor=NAVY)
    subhdr_font = Font(name="Microsoft YaHei", size=10, bold=True, color="1B365D")
    subhdr_fill = PatternFill("solid", fgColor=ACCENT_FILL)
    body_font = Font(name="Microsoft YaHei", size=9.5, color="1E293B")
    bold_font = Font(name="Microsoft YaHei", size=9.5, bold=True, color="1B365D")
    link_font = Font(name="Microsoft YaHei", size=9, color="0369A1", underline="single")
    alt_fill = PatternFill("solid", fgColor=ALT_FILL)
    white_fill = PatternFill("solid", fgColor="FFFFFF")

    # ==========================================================
    # Sheet 1: 50篇核心文献证据矩阵 (16 columns)
    # ==========================================================
    ws1 = wb.active
    ws1.title = "50篇核心文献证据矩阵"
    ws1.views.sheetView[0].showGridLines = True

    headers1 = [
        ("编号", 7),
        ("规范简称", 20),
        ("发表年份", 9),
        ("第一作者及合作者", 24),
        ("论文标题 (英文原文)", 38),
        ("来源期刊", 26),
        ("DOI 链接", 26),
        ("OpenAlex被引", 12),
        ("所属子主题", 24),
        ("AI / 大数据技术", 26),
        ("韧性阶段", 18),
        ("理论视角", 22),
        ("研究方法与数据来源", 28),
        ("核心发现 (中文精要)", 44),
        ("研究局限与未完成空白", 42),
        ("核心关键词", 28),
    ]

    ws1.row_dimensions[1].height = 30
    for col_idx, (h_title, h_w) in enumerate(headers1, 1):
        c = ws1.cell(row=1, column=col_idx, value=h_title)
        c.font = header_font
        c.fill = header_fill
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = cell_border
        ws1.column_dimensions[get_column_letter(col_idx)].width = h_w

    for idx, p in enumerate(papers, 2):
        kw_str = "; ".join(p.get("keywords") or [])
        row_vals = [
            p["id"],
            p["citation_short"],
            p["year"],
            p["authors"],
            p["title"],
            p["journal"],
            p["doi"],
            p["cited_by_count"],
            p["theme_name"],
            p["ai_tech"],
            p["resilience_phase"],
            p["theory"],
            p["method_data"],
            p["key_findings_zh"],
            p["limitations_gaps_zh"],
            kw_str,
        ]
        fill_use = alt_fill if idx % 2 == 1 else white_fill
        for col_idx, val in enumerate(row_vals, 1):
            cell = ws1.cell(row=idx, column=col_idx, value=val)
            cell.fill = fill_use
            cell.border = cell_border
            if col_idx == 1:
                cell.font = bold_font
                cell.alignment = Alignment(horizontal="center", vertical="top", wrap_text=True)
            elif col_idx in (3, 8):
                cell.font = body_font
                cell.alignment = Alignment(horizontal="center", vertical="top")
                if col_idx == 8:
                    cell.number_format = "#,##0"
            elif col_idx == 7:
                cell.hyperlink = p["doi"]
                cell.font = link_font
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            else:
                cell.font = body_font
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

        ws1.row_dimensions[idx].height = estimate_row_height(
            [(str(row_vals[c]), headers1[c][1]) for c in range(len(headers1))], base_line_pt=13.8
        )

    ws1.freeze_panes = "C2"
    ws1.auto_filter.ref = f"A1:{get_column_letter(len(headers1))}51"

    # ==========================================================
    # Sheet 2: PRISMA筛选与分布统计
    # ==========================================================
    ws2 = wb.create_sheet("PRISMA筛选与分布统计")
    ws2.column_dimensions["A"].width = 34
    ws2.column_dimensions["B"].width = 16
    ws2.column_dimensions["C"].width = 16
    ws2.column_dimensions["D"].width = 48

    def style_section_title(ws, row, title_text, end_col=4):
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=end_col)
        c = ws.cell(row=row, column=1, value=title_text)
        c.font = Font(name="Microsoft YaHei", size=11, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=SUB_NAVY)
        c.alignment = Alignment(horizontal="left", vertical="center")
        ws.row_dimensions[row].height = 24

    r = 1
    style_section_title(ws2, r, "一、PRISMA 文献检索与筛选漏斗（检索源：OpenAlex，2016–2026 英文期刊）")
    r += 1
    for ci, h in enumerate(["筛选阶段", "文献数量", "占比/保留率", "说明"], 1):
        c = ws2.cell(r, ci, h)
        c.font = subhdr_font
        c.fill = subhdr_fill
        c.border = cell_border
        c.alignment = Alignment(horizontal="center", vertical="center")
    r += 1
    prisma_rows = [
        ("原始检索命中（6组复合检索式合计）", prisma["raw_total"], "100.0%", "覆盖 BDA/AI/ML/DL/GNN/Digital Twin/RL/LLM 多维关键词"),
        ("去除重复文献（DOI / 标题去重）", prisma["duplicates_removed"], f"{prisma['duplicates_removed']/prisma['raw_total']*100:.1f}%", "剔除跨检索池重复记录"),
        ("初筛进入题录与摘要评估", prisma["records_screened"], f"{prisma['records_screened']/prisma['raw_total']*100:.1f}%", "进入人工与规则复合筛选"),
        ("剔除：元数据或摘要缺失", prisma["excluded_missing_metadata_or_abstract"], f"{prisma['excluded_missing_metadata_or_abstract']/prisma['records_screened']*100:.1f}%", "无DOI、无期刊名或无完整英文摘要（<45词）"),
        ("剔除：非目标刊物/会议/勘误", prisma["excluded_non_target_venue_or_type"], f"{prisma['excluded_non_target_venue_or_type']/prisma['records_screened']*100:.1f}%", "会议论文集、非同行评审或低质开源期刊"),
        ("剔除：偏离核心主题", prisma["excluded_off_topic"], f"{prisma['excluded_off_topic']/prisma['records_screened']*100:.1f}%", "如LLM软件供应链、纯人权映射等非物理/商贸SCM韧性主题"),
        ("合格候选池（Eligible Pool）", prisma["eligible_pool"], f"{prisma['eligible_pool']/prisma['records_screened']*100:.1f}%", "按 T1–T6 子主题与早/中/近期分层择优"),
        ("最终纳入核心证据矩阵", prisma["final_included"], f"{prisma['final_included']/prisma['records_screened']*100:.1f}%", "严格编号 [S01]–[S50]，均已逐篇通读摘要编码"),
    ]
    for label, cnt, pct, note in prisma_rows:
        for ci, v in enumerate([label, cnt, pct, note], 1):
            c = ws2.cell(r, ci, v)
            c.font = bold_font if "最终纳入" in label else body_font
            c.border = cell_border
            c.alignment = Alignment(horizontal="center" if ci in (2, 3) else "left", vertical="center", wrap_text=True)
        ws2.row_dimensions[r].height = 22
        r += 1

    r += 1
    style_section_title(ws2, r, "二、50篇核心文献子主题分布（Excel 动态公式统计）")
    r += 1
    for ci, h in enumerate(["子主题编号与名称", "纳入篇数", "篇数占比", "平均被引次数"], 1):
        c = ws2.cell(r, ci, h)
        c.font = subhdr_font
        c.fill = subhdr_fill
        c.border = cell_border
        c.alignment = Alignment(horizontal="center", vertical="center")
    r += 1
    theme_start = r
    for sr in SYNTHESIS_ROWS:
        tname = sr["theme_label"]
        ws2.cell(r, 1, tname).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws2.cell(r, 2, f"=COUNTIF('50篇核心文献证据矩阵'!$I$2:$I$51, A{r})")
        ws2.cell(r, 3, f"=B{r}/50")
        ws2.cell(r, 4, f"=AVERAGEIF('50篇核心文献证据矩阵'!$I$2:$I$51, A{r}, '50篇核心文献证据矩阵'!$H$2:$H$51)")
        for ci in range(1, 5):
            c = ws2.cell(r, ci)
            c.font = body_font
            c.border = cell_border
            if ci > 1:
                c.alignment = Alignment(horizontal="center", vertical="center")
        ws2.cell(r, 3).number_format = "0.0%"
        ws2.cell(r, 4).number_format = "#,##0.0"
        ws2.row_dimensions[r].height = 24
        r += 1
    ws2.cell(r, 1, "合计").font = bold_font
    ws2.cell(r, 2, f"=SUM(B{theme_start}:B{r-1})").font = bold_font
    ws2.cell(r, 3, f"=SUM(C{theme_start}:C{r-1})").font = bold_font
    ws2.cell(r, 4, "='50篇核心文献证据矩阵'!$H$2:$H$51").value = "=AVERAGE('50篇核心文献证据矩阵'!$H$2:$H$51)"
    ws2.cell(r, 4).font = bold_font
    for ci in range(1, 5):
        ws2.cell(r, ci).border = cell_border
        if ci > 1:
            ws2.cell(r, ci).alignment = Alignment(horizontal="center", vertical="center")
    ws2.cell(r, 3).number_format = "0.0%"
    ws2.cell(r, 4).number_format = "#,##0.0"
    r += 2

    style_section_title(ws2, r, "三、年度发文分布（2018–2026）与主要期刊来源")
    r += 1
    for ci, h in enumerate(["发表年份", "文献篇数", "主要来源期刊（Top 10）", "刊发篇数"], 1):
        c = ws2.cell(r, ci, h)
        c.font = subhdr_font
        c.fill = subhdr_fill
        c.border = cell_border
        c.alignment = Alignment(horizontal="center", vertical="center")
    r += 1
    years_list = list(range(2018, 2027))
    top_journals = Counter(p["journal"] for p in papers).most_common(10)
    max_rows = max(len(years_list), len(top_journals))
    for i in range(max_rows):
        if i < len(years_list):
            y = years_list[i]
            ws2.cell(r, 1, y).alignment = Alignment(horizontal="center", vertical="center")
            ws2.cell(r, 2, f"=COUNTIF('50篇核心文献证据矩阵'!$C$2:$C$51, A{r})").alignment = Alignment(horizontal="center", vertical="center")
        if i < len(top_journals):
            jn, jc = top_journals[i]
            ws2.cell(r, 3, jn).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            ws2.cell(r, 4, jc).alignment = Alignment(horizontal="center", vertical="center")
        for ci in range(1, 5):
            ws2.cell(r, ci).font = body_font
            ws2.cell(r, ci).border = cell_border
        ws2.row_dimensions[r].height = 22
        r += 1

    # ==========================================================
    # Sheet 3: 主题综合四栏与大一选题映射
    # ==========================================================
    ws3 = wb.create_sheet("主题综合四栏与大一选题映射")
    cols3 = [
        ("研究子主题", 24),
        ("代表文献群（严格来自[S01–S50]）", 34),
        ("当前已有进展（大家在做什么）", 48),
        ("未完成之处与空白（标注[Sxx]）", 48),
        ("大一商贸大数据专业可切入小研究问题", 42),
    ]
    ws3.row_dimensions[1].height = 30
    for ci, (t, w) in enumerate(cols3, 1):
        c = ws3.cell(1, ci, t)
        c.font = header_font
        c.fill = header_fill
        c.border = cell_border
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws3.column_dimensions[get_column_letter(ci)].width = w

    p_map = {p["id"]: p for p in papers}
    r = 2
    for idx, sr in enumerate(SYNTHESIS_ROWS):
        rep_lines = [f"[{sid}] {p_map[sid]['citation_short']}, {p_map[sid]['journal']}" for sid in sr["paper_ids"]]
        rep_txt = "\n".join(rep_lines)
        gaps_txt = "\n".join(f"{i+1}. {g}" for i, g in enumerate(sr["gaps"]))
        vals = [sr["theme_label"], rep_txt, sr["progress"], gaps_txt, sr["freshman_rq"]]
        fill_use = alt_fill if idx % 2 == 1 else white_fill
        for ci, v in enumerate(vals, 1):
            c = ws3.cell(r, ci, v)
            c.font = bold_font if ci == 1 else body_font
            c.fill = fill_use
            c.border = cell_border
            c.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        ws3.row_dimensions[r].height = estimate_row_height(
            [(vals[ci], cols3[ci][1]) for ci in range(5)], base_line_pt=14.0
        )
        r += 1

    r += 1
    ws3.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    sec = ws3.cell(r, 1, "附表：面向大一商贸大数据专业（偏 AI/算法落地）的 4 个可切入小研究问题详表")
    sec.font = Font(name="Microsoft YaHei", size=10.5, bold=True, color="FFFFFF")
    sec.fill = PatternFill("solid", fgColor=SUB_NAVY)
    sec.alignment = Alignment(horizontal="left", vertical="center")
    ws3.row_dimensions[r].height = 24
    r += 1

    rq_headers = ["问题编号与名称", "对应缺口与支撑文献[Sxx]", "核心研究问题（RQ）", "公开数据集与技术栈", "MVP 实验步骤与适用场景"]
    for ci, h in enumerate(rq_headers, 1):
        c = ws3.cell(r, ci, h)
        c.font = subhdr_font
        c.fill = subhdr_fill
        c.border = cell_border
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws3.row_dimensions[r].height = 26
    r += 1

    for idx, rq in enumerate(FRESHMAN_RQS):
        c1 = f"{rq['rq_id']}：{rq['title']}"
        c2 = f"跨主题缺口 {rq['gap_ref']}\n支撑文献：[{', '.join(rq['target_gaps'])}]"
        c3 = rq["research_question"]
        c4 = f"数据集：{rq['dataset']}\n技术栈：{rq['tech_stack']}"
        c5 = f"实验步骤：{rq['mvp_steps']}\n适用场景：{rq['venue_fit']}"
        vals = [c1, c2, c3, c4, c5]
        fill_use = alt_fill if idx % 2 == 1 else white_fill
        for ci, v in enumerate(vals, 1):
            c = ws3.cell(r, ci, v)
            c.font = bold_font if ci == 1 else body_font
            c.fill = fill_use
            c.border = cell_border
            c.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        ws3.row_dimensions[r].height = estimate_row_height(
            [(vals[ci], cols3[ci][1]) for ci in range(5)], base_line_pt=14.0
        )
        r += 1

    out_path = OUT / "01_供应链韧性AI大数据_50篇核心文献证据矩阵.xlsx"
    wb.save(out_path)
    print("Saved Excel:", out_path)


if __name__ == "__main__":
    main()
