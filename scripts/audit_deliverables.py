import json
import pathlib
import re
import sys

import openpyxl
from pypdf import PdfReader

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA = BASE / "data"
OUT = BASE / "outputs"
TMP = BASE / "tmp"
sys.path.insert(0, str(BASE / "scripts"))
from synthesis_data import SYNTHESIS_ROWS


def extract_bracket_s_ids(text: str) -> list[str]:
    found = []
    for block in re.findall(r"\[([^\[\]]+)\]", text):
        # check if block looks like citation list containing Sxx
        if re.search(r"\bS\d{2}\b", block):
            ids = re.findall(r"\bS\d{2}\b", block)
            found.extend(ids)
            # Ensure no out-of-range S-codes like S51 or S99
            all_s = re.findall(r"\bS\d+\b", block)
            for s in all_s:
                if s not in ids:
                    found.append(s)
    return found


def main():
    errors = []
    papers = json.load(open(DATA / "papers_50_coded.json", encoding="utf-8"))
    valid_ids = {f"S{i:02d}" for i in range(1, 51)}

    # 1. Verify 50 unique coded papers
    ids = [p["id"] for p in papers]
    dois = [p["doi"].lower().strip() for p in papers]
    titles = [re.sub(r"\s+", " ", p["title"].lower().strip()) for p in papers]
    if len(papers) != 50 or set(ids) != valid_ids:
        errors.append(f"Expected 50 unique IDs S01..S50, got {len(papers)}")
    if len(set(dois)) != 50:
        errors.append(f"Duplicate DOIs detected: {50 - len(set(dois))}")
    if len(set(titles)) != 50:
        errors.append(f"Duplicate titles detected: {50 - len(set(titles))}")

    # 2. Verify 4-column synthesis coverage and gap citations
    covered_in_4col = set()
    gap_bullets_without_cite = 0
    for sr in SYNTHESIS_ROWS:
        covered_in_4col.update(sr["paper_ids"])
        for g in sr["gaps"]:
            g_ids = extract_bracket_s_ids(g)
            if not g_ids:
                gap_bullets_without_cite += 1
            for gid in g_ids:
                if gid not in valid_ids:
                    errors.append(f"Out-of-matrix ID in gap: {gid}")
    uncovered = sorted(valid_ids - covered_in_4col)
    if uncovered:
        errors.append(f"Uncovered papers in 4-col synthesis: {uncovered}")
    if gap_bullets_without_cite > 0:
        errors.append(f"Gap bullets missing [Sxx] citation: {gap_bullets_without_cite}")

    # 3. Verify closed-set citations across 4-col HTML, 3-page MD, 3-page HTML, Excel Sheet 3
    four_html = (TMP / "four_col_table.html").read_text(encoding="utf-8")
    three_md = (OUT / "03_供应链韧性AI大数据_三页文献综述.md").read_text(encoding="utf-8")
    three_html = (TMP / "three_page_review.html").read_text(encoding="utf-8")

    out_of_matrix = []
    for label, txt in [("four_col_table.html", four_html), ("three_page_review.md", three_md), ("three_page_review.html", three_html)]:
        for sid in extract_bracket_s_ids(txt):
            if sid not in valid_ids:
                out_of_matrix.append((label, sid))
        # Also verify no classical "(Author, 20xx)" out-of-matrix citation crept in
        # Note: "(2018–2026)" or "(2024)" in citation_short from matrix is ok, check "(Name, 20xx)" or "et al." outside [Sxx]
        for m in re.findall(r"\([A-Z][a-zA-Z\-]+\s*(?:et al\.|,)\s*(?:19|20)\d{2}\)", txt):
            out_of_matrix.append((label, m))

    if out_of_matrix:
        errors.append(f"Out-of-matrix citations found: {out_of_matrix}")

    # 4. Verify Excel workbook
    xlsx_path = OUT / "01_供应链韧性AI大数据_50篇核心文献证据矩阵.xlsx"
    if not xlsx_path.exists():
        errors.append("Missing Excel file")
        sheet_cnt = 0
    else:
        wb = openpyxl.load_workbook(xlsx_path, data_only=False)
        sheet_cnt = len(wb.sheetnames)
        if sheet_cnt != 3:
            errors.append(f"Expected 3 Excel sheets, got {sheet_cnt}")
        ws1 = wb["50篇核心文献证据矩阵"]
        if ws1.max_row != 51:
            errors.append(f"Expected 51 rows in Sheet 1, got {ws1.max_row}")
        ws3 = wb["主题综合四栏与大一选题映射"]
        for row in ws3.iter_rows(min_row=2, values_only=True):
            for val in row:
                if val:
                    for sid in extract_bracket_s_ids(str(val)):
                        if sid not in valid_ids:
                            errors.append(f"Out-of-matrix ID in Excel Sheet 3: {sid}")

    # 5. Verify PDFs & exact 3 pages
    pdf_4col = OUT / "02_供应链韧性AI大数据_主题综合四栏表.pdf"
    pdf_3pg = OUT / "03_供应链韧性AI大数据_三页文献综述.pdf"
    p4_pages = len(PdfReader(str(pdf_4col)).pages) if pdf_4col.exists() else 0
    p3_pages = len(PdfReader(str(pdf_3pg)).pages) if pdf_3pg.exists() else 0
    if p4_pages < 1:
        errors.append("4-col PDF missing or empty")
    if p3_pages != 3:
        errors.append(f"3-page review PDF must be EXACTLY 3 pages, got {p3_pages}")

    # 6. Verify CiteSpace files & WoS count
    cs_dir = OUT / "04_CiteSpace图谱"
    wos_path = cs_dir / "download_50_wos.txt"
    wos_records = 0
    if wos_path.exists():
        wos_records = sum(1 for line in wos_path.read_text(encoding="utf-8").splitlines() if line.strip() == "ER")
    if wos_records != 50:
        errors.append(f"Expected 50 WoS ER records, got {wos_records}")

    pngs = list(cs_dir.glob("*.png"))
    if len(pngs) != 3:
        errors.append(f"Expected 3 CiteSpace PNGs, got {len(pngs)}")

    print(f"Papers: {len(papers)}")
    print(f"Out-of-matrix citations: {len(out_of_matrix)}")
    print(f"Uncovered papers in 4-col table: {len(uncovered)}")
    print(f"Gap bullets without [Sxx]: {gap_bullets_without_cite}")
    print(f"Excel sheets: {sheet_cnt}")
    print(f"4-col PDF pages: {p4_pages}")
    print(f"Review PDF pages: {p3_pages}")
    print(f"WoS records: {wos_records}")
    print(f"CiteSpace PNGs: {len(pngs)}")

    if errors:
        print("AUDIT FAILED:")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
