"""按字符样式“品牌名”统一替换品牌名，并重建四份 PDF 与两份 DOCX。"""

import argparse
import json
import os
import subprocess
import sys

from docx import Document

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "config", "brand.json")
DOCX_DIR = os.path.join(ROOT, "docx")
SRC_DIR = os.path.join(ROOT, "src")


def update_config(name):
    with open(CONFIG, encoding="utf-8") as fh:
        cfg = json.load(fh)
    old = cfg["brand_name"]
    cfg["brand_name"] = name
    with open(CONFIG, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return old


def replace_in_paragraphs(paragraphs, name, counter):
    for p in paragraphs:
        for run in p.runs:
            style = run.style.name if run.style is not None else ""
            if style == "品牌名" and run.text.strip():
                run.text = name
                counter[0] += 1


def update_docx(path, name):
    doc = Document(path)
    counter = [0]
    replace_in_paragraphs(doc.paragraphs, name, counter)
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                replace_in_paragraphs(cell.paragraphs, name, counter)
    for section in doc.sections:
        for part in (section.header, section.footer):
            replace_in_paragraphs(part.paragraphs, name, counter)
            for t in part.tables:
                for row in t.rows:
                    for cell in row.cells:
                        replace_in_paragraphs(cell.paragraphs, name, counter)
    doc.save(path)
    return counter[0]


def rebuild():
    py = sys.executable
    steps = [
        ["build_manual.py", "../pdf", "rgb"],
        ["build_manual.py", "../pdf", "cmyk"],
        ["build_card.py", "../pdf", "rgb"],
        ["build_card.py", "../pdf", "cmyk"],
        ["build_docx.py"],
        ["preflight.py"],
    ]
    for step in steps:
        subprocess.run([py] + step, cwd=SRC_DIR, check=True)


def main():
    ap = argparse.ArgumentParser(description="统一替换品牌名并重建交付文件")
    ap.add_argument("--name", required=True, help="新的品牌名")
    ap.add_argument("--no-rebuild", action="store_true", help="只改配置与 DOCX，不重建 PDF")
    args = ap.parse_args()
    old = update_config(args.name)
    print("config/brand.json: {} -> {}".format(old, args.name))
    total = 0
    for name in ("manual-source.docx", "card-source.docx"):
        path = os.path.join(DOCX_DIR, name)
        if os.path.exists(path):
            n = update_docx(path, args.name)
            total += n
            print("{}: 替换 {} 处品牌名 run".format(name, n))
    print("合计替换 {} 处".format(total))
    if not args.no_rebuild:
        rebuild()
        print("PDF 与 DOCX 已按新品牌名重建")


if __name__ == "__main__":
    main()
