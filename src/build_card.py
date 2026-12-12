"""构建 A4 单页双面速查卡：屏幕版与印刷版。"""

import json
import os
import sys

from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

import content
import design as D
import pdfkit
from pdfkit import Sheet, crop_marks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(ROOT, "assets", "fonts")
BRAND_FILE = os.path.join(ROOT, "config", "brand.json")
MARGIN = 18.0 * mm
CONTENT_W = D.TRIM_W - 2 * MARGIN
BOTTOM = 16.0


def load_brand():
    with open(BRAND_FILE, encoding="utf-8") as fh:
        return json.load(fh)


def front(sheet):
    card = content.CARD["front"]
    sheet.rect(0, D.TRIM_H - 74 * mm, D.TRIM_W, 74 * mm, fill="ink", full_bleed=True)
    sheet.rect(0, D.TRIM_H - 74 * mm, D.TRIM_W, 3.0, fill="accent", full_bleed=True)
    sheet.text_at(MARGIN, D.TRIM_H - 20 * mm, content.fmt(card["eyebrow"], sheet.brand), 9.0,
                  D.FONT_REGULAR, "paper")
    sheet.text_at(MARGIN, D.TRIM_H - 40 * mm, card["title"], 38.0, D.FONT_BOLD, "paper")
    sheet.text_at(MARGIN, D.TRIM_H - 52 * mm, card["subtitle"], 11.5, D.FONT_REGULAR, "paper")
    sheet.text_at(D.TRIM_W - MARGIN, D.TRIM_H - 20 * mm, "A4 · 双面", 8.0, D.FONT_REGULAR,
                  "paper", align="right")

    sheet.text_at(MARGIN, D.TRIM_H - 96 * mm, card["kw_title"], 10.0, D.FONT_BOLD, "muted")
    gap = 6 * mm
    kw_w = (CONTENT_W - gap) / 2.0
    kw_h = 30 * mm
    for i, (word, note) in enumerate(content.KEYWORDS):
        col = i % 2
        row = i // 2
        x = MARGIN + col * (kw_w + gap)
        top = D.TRIM_H - 108 * mm - row * (kw_h + 4 * mm)
        sheet.rect(x, top - kw_h, kw_w, kw_h, fill="tint")
        sheet.rect(x, top - kw_h, 1.8, kw_h, fill="accent")
        sheet.text_at(x + 8, top - 18.0, word, 24.0, D.FONT_BOLD, "ink")
        sheet.para(x + 8, top - 32.0, kw_w - 16, note, size=8.2, leading=11.4, color="ink_soft",
                   bottom=BOTTOM, tag="card-kw")

    pr_head = D.TRIM_H - 186 * mm
    sheet.rect(MARGIN, pr_head - 2.0, 2.4, 11.0, fill="accent")
    sheet.text_at(MARGIN + 8, pr_head, card["pr_title"], 10.5, D.FONT_BOLD, "ink")
    pr_gap = 8 * mm
    pr_w = (CONTENT_W - pr_gap) / 2.0
    for i, text in enumerate(content.PRINCIPLES):
        col = i % 2
        row = i // 2
        x = MARGIN + col * (pr_w + pr_gap)
        py = D.TRIM_H - 198 * mm - row * 11.5 * mm
        sheet.text_at(x, py, "{:02d}".format(i + 1), 9.0, D.FONT_BOLD, "accent")
        lines = pdfkit.wrap_runs([(text, D.FONT_REGULAR, "text")], 9.4, pr_w - 20)
        ty = py
        for line in lines:
            sheet.runs_at(x + 18, ty, line, 9.4)
            ty -= 12.6

    band_top = D.TRIM_H - 246 * mm
    sheet.text_at(MARGIN, band_top, card["steps_title"], 9.0, D.FONT_BOLD, "muted")
    step_w = (CONTENT_W - 12 * mm) / 3.0
    for i, (num, text) in enumerate(card["steps"]):
        x = MARGIN + i * (step_w + 6 * mm)
        box_top = band_top - 6 * mm
        sheet.rect(x, box_top - 20 * mm, step_w, 20 * mm, fill="tint")
        sheet.text_at(x + 7, box_top - 6 * mm, num, 10.5, D.FONT_BOLD, "accent")
        sheet.para(x + 7, box_top - 12 * mm, step_w - 14, text, size=7.8, leading=10.4,
                   color="ink_soft", bottom=BOTTOM, tag="card-steps")

    sheet.rule(MARGIN, D.TRIM_W - MARGIN, 22 * mm, 0.5, "line")
    sheet.text_at(MARGIN, 15 * mm, content.fmt(card["foot"], sheet.brand), 8.0, D.FONT_REGULAR,
                  "muted")
    sheet.text_at(D.TRIM_W - MARGIN, 15 * mm, sheet.brand, 8.0, D.FONT_BOLD, "ink", align="right")


def back(sheet):
    card = content.CARD["back"]
    sheet.rect(0, D.TRIM_H - 26 * mm, D.TRIM_W, 26 * mm, fill="ink", full_bleed=True)
    sheet.text_at(MARGIN, D.TRIM_H - 17 * mm, card["title"], 17.0, D.FONT_BOLD, "paper")
    sheet.text_at(D.TRIM_W - MARGIN, D.TRIM_H - 17 * mm, "A4 · 双面", 8.0, D.FONT_REGULAR,
                  "paper", align="right")
    sheet.text_at(MARGIN, D.TRIM_H - 38 * mm, card["subtitle"], 8.8, D.FONT_REGULAR, "muted")

    def sec_head(y_mm, text):
        y = D.TRIM_H - y_mm * mm
        sheet.rect(MARGIN, y - 2.0, 2.4, 10.5, fill="accent")
        sheet.text_at(MARGIN + 8, y, text, 10.0, D.FONT_BOLD, "ink")
        return y

    sec_head(52, card["sections"][0][0])
    col_w = (CONTENT_W - 10 * mm) / 2.0
    for i, (word, fix) in enumerate(content.CARD_BANNED):
        col = i % 2
        row = i // 2
        x = MARGIN + col * (col_w + 10 * mm)
        top = D.TRIM_H - 68 * mm - row * 17 * mm
        sheet.text_at(x, top, word, 9.8, D.FONT_BOLD, "ink")
        sheet.text_at(x, top - 11.0, "→ " + fix, 8.2, D.FONT_REGULAR, "muted")

    sec_head(166, card["sections"][1][0])
    y = D.TRIM_H - 180 * mm
    for text in content.CARD_PUNCT:
        lines = pdfkit.wrap_runs([(text, D.FONT_REGULAR, "text")], 8.8, CONTENT_W - 16)
        sheet.text_at(MARGIN, y, "·", 8.8, D.FONT_BOLD, "accent")
        ty = y
        for line in lines:
            sheet.runs_at(MARGIN + 12, ty, line, 8.8)
            ty -= 12.6
        y = ty - 3.4

    sec_head(226, card["sections"][2][0])
    y = D.TRIM_H - 240 * mm
    for text in content.CARD_BUTTONS:
        lines = pdfkit.wrap_runs([(text, D.FONT_REGULAR, "text")], 8.8, CONTENT_W - 16)
        sheet.text_at(MARGIN, y, "·", 8.8, D.FONT_BOLD, "accent")
        ty = y
        for line in lines:
            sheet.runs_at(MARGIN + 12, ty, line, 8.8)
            ty -= 12.6
        y = ty - 3.4

    sheet.rule(MARGIN, D.TRIM_W - MARGIN, 22 * mm, 0.5, "line")
    sheet.text_at(MARGIN, 15 * mm, card["foot"], 8.0, D.FONT_REGULAR, "muted")
    sheet.text_at(D.TRIM_W - MARGIN, 15 * mm, sheet.brand, 8.0, D.FONT_BOLD, "ink", align="right")


def build(out_path, mode, build_dir):
    D.register_fonts(FONT_DIR)
    cfg = load_brand()
    brand, version = cfg["brand_name"], cfg["version"]
    bleed = D.BLEED if mode == "cmyk" else 0.0
    media_w = D.TRIM_W + 2 * bleed
    media_h = D.TRIM_H + 2 * bleed
    ctx = {"mode": mode, "bleed": bleed, "brand": brand, "version": version,
           "palette": D.Palette(mode)}
    c = canvas.Canvas(
        out_path,
        pagesize=(media_w, media_h),
        initialFontName=D.FONT_REGULAR,
        initialFontSize=10,
        enforceColorSpace=("cmyk" if mode == "cmyk" else "rgb"),
        pdfVersion=(1, 4),
        trimBox=(bleed, bleed, bleed + D.TRIM_W, bleed + D.TRIM_H),
        bleedBox=(0, 0, media_w, media_h),
    )
    c.setTitle("语气速查卡　{}".format(version))
    c.setAuthor("品牌与内容团队")
    c.setSubject("{} 语气速查卡：A4 双面".format(brand))
    c.setCreator("build_card.py")
    c.setKeywords("语气指南, 速查卡, A4, 双面")
    s = Sheet(c, ctx, "pg01")
    front(s)
    crop_marks(s)
    c.showPage()
    s = Sheet(c, ctx, "pg02")
    back(s)
    crop_marks(s)
    c.showPage()
    c.save()
    manifest = {"mode": mode, "brand": brand, "version": version, "pages": ["正面", "背面"],
                "file": os.path.basename(out_path)}
    os.makedirs(build_dir, exist_ok=True)
    with open(os.path.join(build_dir, "manifest-card-{}.json".format(mode)), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
    return manifest


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "pdf"
    mode = sys.argv[2] if len(sys.argv) > 2 else "rgb"
    os.makedirs(out_dir, exist_ok=True)
    name = "card-screen.pdf" if mode == "rgb" else "card-print.pdf"
    m = build(os.path.join(out_dir, name), mode, os.path.join(ROOT, "build"))
    print("built", name, "pages:", len(m["pages"]))
