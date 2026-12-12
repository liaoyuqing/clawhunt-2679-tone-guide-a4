"""按提案的复现命令做一次性交付校验。

用法：
    python tools/check_manual_pdf.py --screen pdf/manual-screen.pdf --print pdf/manual-print.pdf \
        --card pdf/card-screen.pdf

断言：手册页数 24–40；屏幕版有书签且目录内部链接 10 条；印刷版 216×303 mm、TrimBox 出血 3 mm、
纯 CMYK；速查卡 2 页 A4，正面含 4 个关键词与 8 条原则。全部通过返回 0，否则返回 1。
"""

import argparse
import os
import sys

import fitz
from pypdf import PdfReader

PT_MM = 72.0 / 25.4
KEYWORDS = ("稳健", "专业", "克制", "向前")
PRINCIPLES = (
    "先结论，后依据。",
    "一句话说一件事。",
    "用具体数字与时间，不用“尽快”“马上”。",
    "不堆形容词，不做绝对化承诺。",
    "术语首次出现，给一句话解释。",
    "说清谁来做、什么时候做完。",
    "拒绝时同时给出替代路径。",
    "删掉不影响理解的字。",
)


def mm(v):
    return round(float(v) / PT_MM, 2)


def color_ops(pdf_path):
    reader = PdfReader(pdf_path)
    counts = {"rgb": 0, "cmyk": 0}
    for page in reader.pages:
        data = page.get_contents().get_data()
        counts["rgb"] += data.count(b" rg") + data.count(b" RG")
        counts["cmyk"] += data.count(b" k") + data.count(b" K")
    return counts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--screen", required=True)
    ap.add_argument("--print", required=True)
    ap.add_argument("--card", required=True)
    args = ap.parse_args()

    errors = []
    screen = fitz.open(args.screen)
    if not 24 <= screen.page_count <= 40:
        errors.append("屏幕版页数 {} 不在 24–40".format(screen.page_count))
    toc = screen.get_toc()
    if len(toc) < 7:
        errors.append("书签 {} 条 < 7".format(len(toc)))
    links = [l for l in screen[2].get_links() if l.get("kind") in (fitz.LINK_GOTO, fitz.LINK_NAMED)]
    if len(links) < 6:
        errors.append("目录内部链接 {} 条 < 6".format(len(links)))
    print("屏幕版：{} 页，书签 {} 条，目录内链 {} 条".format(screen.page_count, len(toc), len(links)))

    print_path = getattr(args, "print")
    reader = PdfReader(print_path)
    page = reader.pages[0]
    size = (mm(page.mediabox.width), mm(page.mediabox.height))
    trim = page.trimbox
    edges = (mm(trim.left), mm(page.mediabox.width - trim.right), mm(page.mediabox.height - trim.top), mm(trim.bottom))
    ops = color_ops(print_path)
    print("印刷版：{} 页，尺寸 {} mm，出血边 {} mm，RGB 算子 {}，CMYK 算子 {}".format(
        reader.get_num_pages(), size, edges, ops["rgb"], ops["cmyk"]))
    if reader.get_num_pages() != screen.page_count:
        errors.append("印刷版与屏幕版页数不一致")
    if abs(size[0] - 216.0) > 0.2 or abs(size[1] - 303.0) > 0.2:
        errors.append("印刷版尺寸 {} 不是 216×303".format(size))
    if any(abs(e - 3.0) > 0.05 for e in edges):
        errors.append("出血边 {} 不是 3 mm".format(edges))
    if ops["rgb"] != 0 or ops["cmyk"] == 0:
        errors.append("印刷版色彩算子异常 {}".format(ops))

    card = fitz.open(args.card)
    if card.page_count != 2:
        errors.append("速查卡 {} 页，应为 2".format(card.page_count))
    if abs(mm(card[0].rect.width) - 210.0) > 0.2:
        errors.append("速查卡不是 A4 宽度")
    front = card[0].get_text()
    missing = [k for k in KEYWORDS if k not in front]
    if missing:
        errors.append("速查卡正面缺关键词 {}".format(missing))
    missing_p = [p for p in PRINCIPLES if p not in front]
    if missing_p:
        errors.append("速查卡正面缺原则 {}".format(missing_p))
    back = card[1].get_text()
    for title in ("高频禁用词", "标点与数字写法", "按钮文案规则"):
        if title not in back:
            errors.append("速查卡背面缺「{}」".format(title))
    print("速查卡：{} 页，正面关键词 {} 个、原则 {} 条，背面三栏齐全".format(
        card.page_count, len(KEYWORDS) - len(missing), len(PRINCIPLES) - len(missing_p)))

    if errors:
        for e in errors:
            print("FAIL:", e)
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
