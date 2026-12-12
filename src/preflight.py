"""印前检查：页面尺寸、TrimBox/BleedBox、色彩空间、字体嵌入、书签与链接。"""

import json
import os
import re
import sys

import fitz
from pypdf import PdfReader

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF_DIR = os.path.join(ROOT, "pdf")
OUT = os.path.join(ROOT, "build")
PT_MM = 72.0 / 25.4


def mm(v):
    return round(float(v) / PT_MM, 2)


def color_ops(page_bytes):
    counts = {}
    for token, key in ((" rg", "RGB填充"), (" RG", "RGB描边"), (" k", "CMYK填充"), (" K", "CMYK描边")):
        counts[key] = page_bytes.count(token.encode())
    return counts


def font_report(path):
    doc = fitz.open(path)
    fonts = []
    seen = set()
    for i in range(doc.page_count):
        for f in doc.get_page_fonts(i):
            name = f[3]
            if name in seen:
                continue
            seen.add(name)
            fonts.append({"name": name, "type": f[1], "embedded": f[2] != "n/a"})
    return fonts


def check(path):
    reader = PdfReader(path)
    doc = fitz.open(path)
    page = reader.pages[0]
    box = page.mediabox
    trim = page.trimbox
    bleed = page.bleedbox
    ops = {"RGB填充": 0, "RGB描边": 0, "CMYK填充": 0, "CMYK描边": 0}
    for i in range(reader.get_num_pages()):
        data = reader.pages[i].get_contents().get_data()
        c = color_ops(data)
        for k, v in c.items():
            ops[k] += v
    links = sum(len(doc[i].get_links()) for i in range(doc.page_count))
    report = {
        "file": os.path.basename(path),
        "pages": reader.get_num_pages(),
        "media_mm": [mm(box.width), mm(box.height)],
        "trim_mm": [mm(trim.left), mm(trim.bottom), mm(trim.width), mm(trim.height)],
        "bleed_mm": [mm(bleed.width), mm(bleed.height)],
        "bleed_edges_mm": {
            "left": mm(trim.left - box.left),
            "right": mm(box.right - trim.right),
            "top": mm(box.top - trim.top) if hasattr(box, "top") else mm(box.height - trim.top - trim.height),
            "bottom": mm(trim.bottom - box.bottom),
        },
        "color_ops": ops,
        "fonts": font_report(path),
        "outline_entries": len(doc.get_toc()),
        "link_annots": links,
        "metadata_title": reader.metadata.get("/Title") if reader.metadata else None,
    }
    return report


def main():
    names = sys.argv[1:] or [
        "manual-screen.pdf", "manual-print.pdf", "card-screen.pdf", "card-print.pdf",
    ]
    os.makedirs(OUT, exist_ok=True)
    reports = []
    for name in names:
        path = os.path.join(PDF_DIR, name)
        rep = check(path)
        reports.append(rep)
        print("=" * 68)
        print("文件:", rep["file"], " 页数:", rep["pages"])
        print("页面尺寸(mm):", rep["media_mm"], " TrimBox(mm):", rep["trim_mm"], " BleedBox(mm):", rep["bleed_mm"])
        print("出血(左/右/上/下 mm):", rep["bleed_edges_mm"])
        print("颜色算子:", rep["color_ops"])
        print("字体:", ", ".join("{} [{}] 嵌入={}".format(f["name"], f["type"], f["embedded"]) for f in rep["fonts"]))
        print("书签:", rep["outline_entries"], "  内部链接注释:", rep["link_annots"])
        ok_rgb = rep["color_ops"]["RGB填充"] + rep["color_ops"]["RGB描边"]
        ok_cmyk = rep["color_ops"]["CMYK填充"] + rep["color_ops"]["CMYK描边"]
        if "print" in name:
            print("判定:CMYK 算子 {} 个,R光 {} 个 -> {}".format(ok_cmyk, ok_rgb, "PASS" if ok_rgb == 0 and ok_cmyk > 0 else "FAIL"))
            edges = rep["bleed_edges_mm"]
            print("判定:出血 3mm -> {}".format("PASS" if all(abs(edges[k] - 3.0) < 0.05 for k in edges) else "FAIL"))
        elif name.startswith("card"):
            print("判定:速查卡双面两页 -> {}".format("PASS" if rep["pages"] == 2 else "FAIL"))
        else:
            print("判定:书签与内链 -> {}".format("PASS" if rep["outline_entries"] > 0 and rep["link_annots"] >= 9 else "FAIL"))
    with open(os.path.join(OUT, "preflight.json"), "w", encoding="utf-8") as fh:
        json.dump(reports, fh, ensure_ascii=False, indent=2)
    print("=" * 68)
    print("报告已写入 build/preflight.json")


if __name__ == "__main__":
    main()
