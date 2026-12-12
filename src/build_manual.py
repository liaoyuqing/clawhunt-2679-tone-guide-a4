"""构建 A4 竖版手册：屏幕版（RGB，书签 + 可点击目录）与印刷版（CMYK，3 mm 出血）。"""

import json
import os
import sys

from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

import content
import design as D
import pdfkit
from pdfkit import Sheet, page_chrome, crop_marks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(ROOT, "assets", "fonts")
BRAND_FILE = os.path.join(ROOT, "config", "brand.json")

CHAPTER_PAGES = content.chapter_pages()  # 每章四页：导语页、正文页、对照页、清单页
PREFACE_PAGE = 4
TOC_PAGE = 3
APPENDIX_A_PAGE = 29
APPENDIX_B_PAGE = 30
VERSION_PAGE = 31

MARGIN = D.MARGIN_LEFT
BOTTOM = D.BODY_BOTTOM
CHAPTER_MAP = (
    ("导语与要点", "一句话说清本章要解决的写作问题"),
    ("正文与示例", "按场景给出的写法与反例"),
    ("是 与 不是", "同一件事的两种写法并排对照"),
    ("落地清单", "五条可逐项勾选的检查项"),
)
CONTENT_W = D.CONTENT_W


def head_y():
    return D.TRIM_H - 33 * mm


def section_heading(sheet, y, text, size=13.5, color="ink", bar="accent"):
    sheet.rect(MARGIN, y - 2.5, 2.6, size * 1.05, fill=bar)
    sheet.text_at(MARGIN + 9, y, text, size, D.FONT_BOLD, color)
    return y - 16.0


def dot_leaders(sheet, x1, x2, y, color="line"):
    c = sheet.c
    c.saveState()
    c.setStrokeColor(sheet.pal(color))
    c.setLineWidth(0.4)
    c.setDash(1.2, 2.4)
    c.line(sheet.X(x1), sheet.Y(y + 1.6), sheet.X(x2), sheet.Y(y + 1.6))
    c.restoreState()


# ---------------- 各页面 ----------------

def page_cover(sheet, no):
    sheet.rect(0, 0, D.TRIM_W, D.TRIM_H, fill="ink", full_bleed=True)
    sheet.rect(0, D.TRIM_H - 6 * mm, D.TRIM_W, 6 * mm, fill="accent", full_bleed=True)
    sheet.text_at(MARGIN, D.TRIM_H - 40 * mm, content.fmt(content.COVER["eyebrow"], sheet.brand),
                  9.5, D.FONT_REGULAR, "paper")
    sheet.rule(MARGIN, MARGIN + 30 * mm, D.TRIM_H - 45 * mm, 1.2, "accent")
    sheet.text_at(MARGIN, D.TRIM_H - 105 * mm, content.COVER["title"], 54, D.FONT_BOLD, "paper")
    sheet.text_at(MARGIN, D.TRIM_H - 118 * mm, content.COVER["subtitle"], 15, D.FONT_REGULAR, "paper")
    sheet.rect(MARGIN, 70 * mm, 62 * mm, 2.0, fill="accent")
    y = 58 * mm
    for line in content.COVER["meta"]:
        sheet.text_at(MARGIN, y, line, 9, D.FONT_REGULAR, "paper")
        y -= 13.0 * mm / 2.6
    sheet.text_at(D.TRIM_W - MARGIN, 28 * mm, content.fmt("{brand}", sheet.brand), 10,
                  D.FONT_BOLD, "paper", align="right")
    c = sheet.c
    c.bookmarkPage("pg01")
    c.addOutlineEntry("封面", "pg01", 0)
    return no + 1


def page_colophon(sheet, no):
    page_chrome(sheet, "出版信息", no)
    sheet.text_at(MARGIN, D.TRIM_H - 42 * mm, "出版信息", 20, D.FONT_BOLD, "ink")
    sheet.rule(MARGIN, D.TRIM_W - MARGIN, D.TRIM_H - 47 * mm, 1.0, "accent")
    y = D.TRIM_H - 60 * mm
    for label, value in content.COLOPHON["rows"]:
        sheet.text_at(MARGIN, y, label, 8.5, D.FONT_BOLD, "muted")
        sheet.para(MARGIN + 28 * mm, y, CONTENT_W - 28 * mm, content.fmt(value, sheet.brand),
                   size=9.6, leading=15.0, color="text", bottom=BOTTOM, tag="colophon")
        y -= 15.0
        sheet.rule(MARGIN, D.TRIM_W - MARGIN, y + 6.0, 0.25, "line")
        y -= 6.0
    sheet.rect(MARGIN, 42 * mm, CONTENT_W, 22 * mm, fill="tint")
    sheet.rect(MARGIN, 42 * mm, 2.4, 22 * mm, fill="accent")
    sheet.para(MARGIN + 8, 58 * mm, CONTENT_W - 16,
               "正文为示例文案。定稿文字到位后，按段落样式替换正文即可，版式、页码与书签无需改动。",
               size=9.2, leading=14.0, color="ink_soft", bottom=BOTTOM, tag="colophon-note")
    c = sheet.c
    c.bookmarkPage("pg02")
    c.addOutlineEntry("出版信息", "pg02", 0)
    return no + 1


TOC_ROWS = [
    ("前言", PREFACE_PAGE),
] + [("第{}章　{}".format(ch["num"], ch["title"]), CHAPTER_PAGES[i])
     for i, ch in enumerate(content.CHAPTERS)] + [
    ("附录 A　写作检查清单", APPENDIX_A_PAGE),
    ("附录 B　术语与禁用词", APPENDIX_B_PAGE),
    ("版本记录", VERSION_PAGE),
]


def page_toc(sheet, no):
    page_chrome(sheet, "目录", no)
    sheet.text_at(MARGIN, D.TRIM_H - 42 * mm, "目录", 22, D.FONT_BOLD, "ink")
    sheet.text_at(MARGIN, D.TRIM_H - 50 * mm, "CONTENTS", 8, D.FONT_REGULAR, "muted")
    sheet.rule(MARGIN, D.TRIM_W - MARGIN, D.TRIM_H - 55 * mm, 1.0, "accent")
    y = D.TRIM_H - 70 * mm
    right_x = D.TRIM_W - MARGIN
    for title, page in TOC_ROWS:
        key = "pg{:02d}".format(page)
        sheet.text_at(MARGIN, y, title, 11.0, D.FONT_BOLD, "ink")
        tw = pdfkit.measure(title, D.FONT_BOLD, 11.0)
        dot_leaders(sheet, MARGIN + tw + 6, right_x - 20, y)
        sheet.text_at(right_x, y, "{:02d}".format(page), 10.0, D.FONT_BOLD, "ink", align="right")
        rect = (sheet.X(MARGIN - 2), sheet.Y(y - 4.5), sheet.X(right_x + 2), sheet.Y(y + 9.0))
        sheet.c.linkRect("", key, rect, relative=0, thickness=0)
        y -= 12.6 * mm
    sheet.para(MARGIN, 46 * mm, CONTENT_W,
               "目录条目为可点击的内部链接，点击后跳转到对应章节首页；PDF 书签与目录条目一一对应。",
               size=8.6, leading=13.0, color="muted", bottom=BOTTOM, tag="toc-note")
    c = sheet.c
    c.bookmarkPage("pg03")
    c.addOutlineEntry("目录", "pg03", 0)
    return no + 1


def page_preface(sheet, no):
    page_chrome(sheet, "前言", no)
    sheet.text_at(MARGIN, D.TRIM_H - 42 * mm, content.PREFACE["title"], 22, D.FONT_BOLD, "ink")
    sheet.rule(MARGIN, D.TRIM_W - MARGIN, D.TRIM_H - 47 * mm, 1.0, "accent")
    y = D.TRIM_H - 60 * mm
    y = sheet.para(MARGIN, y, CONTENT_W, content.PREFACE["lead"], size=13.0, leading=21.0,
                   color="ink_soft", space_after=10.0, bottom=BOTTOM, tag="preface-lead")
    for p in content.PREFACE["paras"]:
        y = sheet.para(MARGIN, y, CONTENT_W, p, first_indent=2 * D.BODY_SIZE, space_after=8.0,
                       bottom=BOTTOM, tag="preface")
    y -= 4.0
    y = section_heading(sheet, y, content.PREFACE["list_title"])
    y = sheet.numbered(MARGIN, y - 6, CONTENT_W, content.PREFACE["list"], gap=7.0, bottom=BOTTOM,
                       tag="preface-list")
    c = sheet.c
    c.bookmarkPage("pg04")
    c.addOutlineEntry("前言", "pg04", 0)
    return no + 1


def page_chapter_opener(sheet, chapter, no, prev_key=None):
    page_chrome(sheet, "第{}章　{}".format(chapter["num"], chapter["title"]), no)
    sheet.text_at(MARGIN, D.TRIM_H - 74 * mm, chapter["num"], 64, D.FONT_BOLD, "accent")
    sheet.text_at(MARGIN, D.TRIM_H - 96 * mm, chapter["title"], 23, D.FONT_BOLD, "ink")
    sheet.rule(MARGIN, MARGIN + 34 * mm, D.TRIM_H - 103 * mm, 1.4, "accent")
    y = D.TRIM_H - 118 * mm
    y = sheet.para(MARGIN, y, CONTENT_W * 0.92, chapter["intro"], size=11.0, leading=19.6,
                   color="ink_soft", space_after=12.0, bottom=BOTTOM, tag="chapter-intro")
    y -= 10.0
    sheet.text_at(MARGIN, y, "本章要点", 9.0, D.FONT_BOLD, "muted")
    y -= 18.0
    for i, point in enumerate(chapter["points"]):
        lines = pdfkit.wrap_runs([(point, D.FONT_REGULAR, "text")], 9.8, CONTENT_W - 40)
        box_h = 14.0 + 15.6 * len(lines)
        sheet.rect(MARGIN, y - box_h, CONTENT_W, box_h, fill="tint")
        sheet.text_at(MARGIN + 8, y - 12.0, "{:02d}".format(i + 1), 9.5, D.FONT_BOLD, "accent")
        sheet.para(MARGIN + 30, y - 12.0, CONTENT_W - 40, point, size=9.8, leading=15.6,
                   bottom=BOTTOM, tag="chapter-point")
        y -= box_h + 7.0
    c = sheet.c
    key = "pg{:02d}".format(no)
    c.bookmarkPage(key)
    c.addOutlineEntry("第{}章　{}".format(chapter["num"], chapter["title"]), key, 0)
    sub_key = key + "a"
    c.bookmarkPage(sub_key)
    strip_top = D.TRIM_H - 218 * mm
    sheet.rule(MARGIN, D.TRIM_W - MARGIN, strip_top + 6.0, 0.6, "line")
    sheet.text_at(MARGIN, strip_top - 8.0, "本章四页怎么读", 9.0, D.FONT_BOLD, "muted")
    card_w = (CONTENT_W - 18 * mm) / 4.0
    for i, (label, desc) in enumerate(CHAPTER_MAP):
        x = MARGIN + i * (card_w + 6 * mm)
        sheet.rect(x, strip_top - 42 * mm, card_w, 26 * mm, fill="tint")
        sheet.text_at(x + 7, strip_top - 20 * mm, label, 9.0, D.FONT_BOLD, "ink")
        sheet.para(x + 7, strip_top - 28 * mm, card_w - 14, desc, size=7.6, leading=10.6,
                   color="ink_soft", bottom=24.0, tag="chapter-map")
    c.addOutlineEntry("导语与三条要点", sub_key, 1)
    return no + 1


def page_chapter_body(sheet, chapter, no, prev_key=None):
    page_chrome(sheet, "第{}章　{}".format(chapter["num"], chapter["title"]), no)
    y = head_y()
    for i, sec in enumerate(chapter["sections"]):
        y = section_heading(sheet, y, sec["h"])
        y -= 4.0
        for p in sec["paras"]:
            y = sheet.para(MARGIN, y, CONTENT_W, p, first_indent=2 * D.BODY_SIZE, space_after=7.0,
                           bottom=BOTTOM, tag="chapter-body")
        if sec.get("bullets"):
            y = sheet.bullets(MARGIN, y, CONTENT_W, sec["bullets"], gap=5.0, bottom=BOTTOM,
                              tag="chapter-bullets")
        y -= 12.0
    quote_top = D.TRIM_H - 190 * mm
    sheet.rect(MARGIN, quote_top - 40 * mm, CONTENT_W, 38 * mm, fill="tint")
    sheet.rect(MARGIN, quote_top - 40 * mm, 2.6, 38 * mm, fill="accent")
    sheet.text_at(MARGIN + 12, quote_top - 12 * mm, "本章一句话", 8.2, D.FONT_BOLD, "accent")
    sheet.para(MARGIN + 12, quote_top - 25 * mm, CONTENT_W - 28, chapter["checklist"]["closing"],
               size=14.5, leading=23.0, color="ink", bottom=BOTTOM, tag="body-quote")
    c = sheet.c
    key = "pg{:02d}".format(no)
    c.bookmarkPage(key)
    c.addOutlineEntry("正文", key, 1)
    return no + 1


def page_chapter_compare(sheet, chapter, no, prev_key=None):
    page_chrome(sheet, "第{}章　{}".format(chapter["num"], chapter["title"]), no)
    y = head_y()
    y = section_heading(sheet, y, "是 / 不是", size=15.0)
    y = sheet.para(MARGIN, y - 2, CONTENT_W, chapter["compare"]["lead"], size=9.6, leading=15.2,
                   color="muted", space_after=10.0, bottom=BOTTOM, tag="compare-lead")
    rows = chapter["compare"]["rows"]
    col_gap = 8.0 * mm
    col_w = (CONTENT_W - col_gap) / 2.0
    top = y
    # 列标题
    sheet.rect(MARGIN, top - 2.0, col_w, 16.0, fill="ink")
    sheet.text_at(MARGIN + 7, top + 5.0, "是", 9.5, D.FONT_BOLD, "paper")
    right_x = MARGIN + col_w + col_gap
    sheet.rect(right_x, top - 2.0, col_w, 16.0, fill="accent")
    sheet.text_at(right_x + 7, top + 5.0, "不是", 9.5, D.FONT_BOLD, "paper")
    y = top - 12.0
    for i, (good, bad) in enumerate(rows):
        g_lines = pdfkit.wrap_runs([(good, D.FONT_REGULAR, "text")], 9.6, col_w - 14)
        b_lines = pdfkit.wrap_runs([(bad, D.FONT_REGULAR, "text")], 9.6, col_w - 14)
        n = max(len(g_lines), len(b_lines))
        box_h = 14.0 + n * 15.2
        sheet.rect(MARGIN, y - box_h + 4.0, col_w, box_h, fill="tint")
        sheet.rect(right_x, y - box_h + 4.0, col_w, box_h, fill="accent_tint")
        sheet.rect(MARGIN, y - box_h + 4.0, 1.8, box_h, fill="ink")
        sheet.rect(right_x, y - box_h + 4.0, 1.8, box_h, fill="accent")
        gy = y - 4.0
        for line in g_lines:
            sheet.runs_at(MARGIN + 8, gy, line, 9.6, align="left", width=col_w - 14)
            gy -= 15.2
        by = y - 4.0
        for line in b_lines:
            sheet.runs_at(right_x + 8, by, line, 9.6, align="left", width=col_w - 14)
            by -= 15.2
        y = y - box_h - 8.0
        if y < BOTTOM + 40:
            break
    y -= 20.0
    if y > 180 * mm:
        sheet.text_at(MARGIN, y, "练习", 9.0, D.FONT_BOLD, "muted")
        y -= 16.0
        sheet.para(MARGIN, y, CONTENT_W,
                   "把右侧三句改写成左侧写法：保留时间、范围与下一步，每句不超过 30 字。",
                   size=9.4, leading=14.4, color="ink_soft", bottom=BOTTOM, tag="compare-practice")
        y -= 22.0
        line_top = y - 8 * mm
        room = line_top - 152 * mm
        n = max(0, min(3, int(room // (14 * mm))))
        if n == 0 and room > 0:
            n = 1
        for i in range(n):
            sheet.rule(MARGIN, D.TRIM_W - MARGIN, line_top - i * 14 * mm, 0.5, "line")
    # 改写的三个动作
    tips = chapter["compare"].get("tips") or []
    if tips:
        pt = 150 * mm
        sheet.text_at(MARGIN, pt, "改写的三个动作", 9.0, D.FONT_BOLD, "ink")
        sheet.rule(MARGIN, D.TRIM_W - MARGIN, pt - 5.0, 0.6, "line")
        ty = pt - 16 * mm
        for i, (head, note) in enumerate(tips):
            sheet.text_at(MARGIN, ty, "{:02d}".format(i + 1), 10.5, D.FONT_BOLD, "accent")
            sheet.text_at(MARGIN + 16 * mm, ty, head, 10.2, D.FONT_BOLD, "ink")
            sheet.para(MARGIN + 16 * mm, ty - 6 * mm, CONTENT_W - 16 * mm, note, size=8.6, leading=12.4,
                       color="ink_soft", bottom=68 * mm, tag="compare-tip")
            ty -= 24 * mm
    sheet.rect(MARGIN, 44 * mm, CONTENT_W, 18 * mm, fill="paper")
    sheet.rule(MARGIN, D.TRIM_W - MARGIN, 62 * mm, 0.6, "line")
    sheet.para(MARGIN, 55 * mm, CONTENT_W, chapter["compare"]["note"], size=9.0, leading=13.6,
               color="muted", bottom=BOTTOM, tag="compare-note")
    c = sheet.c
    key = "pg{:02d}".format(no)
    c.bookmarkPage(key)
    c.addOutlineEntry("是 / 不是 对照", key, 1)
    return no + 1


def page_chapter_checklist(sheet, chapter, no, prev_key=None):
    page_chrome(sheet, "第{}章　{}".format(chapter["num"], chapter["title"]), no)
    y = head_y()
    y = section_heading(sheet, y, chapter["checklist"]["title"], size=15.0)
    y = sheet.numbered(MARGIN, y - 4, CONTENT_W, chapter["checklist"]["items"], gap=9.0,
                       bottom=BOTTOM, tag="checklist")
    y -= 10.0
    sheet.rect(MARGIN, y - 26 * mm, CONTENT_W, 26 * mm, fill="ink")
    sheet.text_at(MARGIN + 10, y - 9 * mm, "一句话", 8.2, D.FONT_BOLD, "accent")
    sheet.para(MARGIN + 10, y - 17 * mm, CONTENT_W - 20, chapter["checklist"]["closing"],
               size=11.0, leading=17.0, color="paper", bottom=BOTTOM, tag="checklist-closing")
    # 本章复核提示
    y2 = y - 34 * mm
    sheet.text_at(MARGIN, y2, "复核方式", 9.0, D.FONT_BOLD, "muted")
    y2 = sheet.para(MARGIN, y2 - 14, CONTENT_W,
                    "把本章对照页右侧的三句话交给同事朗读，再让对方复述要点：复述不出的部分，就是语气盖过内容的位置。",
                    size=9.2, leading=14.6, color="ink_soft", bottom=BOTTOM, tag="checklist-tip")
    strip_top = D.TRIM_H - 168 * mm
    sheet.rule(MARGIN, D.TRIM_W - MARGIN, strip_top + 3.0, 0.6, "line")
    sheet.text_at(MARGIN, strip_top - 8.0, "三条要点回顾", 9.0, D.FONT_BOLD, "muted")
    card_w = (CONTENT_W - 12 * mm) / 3.0
    for i, point in enumerate(chapter["points"]):
        x = MARGIN + i * (card_w + 6 * mm)
        sheet.rect(x, strip_top - 30 * mm, card_w, 22 * mm, fill="tint")
        sheet.text_at(x + 6, strip_top - 14 * mm, "{:02d}".format(i + 1), 8.4, D.FONT_BOLD, "accent")
        sheet.para(x + 6, strip_top - 20 * mm, card_w - 12, point, size=7.8, leading=11.2,
                   bottom=BOTTOM, tag="checklist-strip")
    c = sheet.c
    key = "pg{:02d}".format(no)
    c.bookmarkPage(key)
    c.addOutlineEntry("落地清单", key, 1)
    return no + 1


def page_appendix_a(sheet, no, prev_key=None):
    page_chrome(sheet, "附录 A　写作检查清单", no)
    y = head_y()
    sheet.text_at(MARGIN, y, "附录 A", 9.0, D.FONT_BOLD, "accent")
    y = sheet.para(MARGIN, y - 22, CONTENT_W, content.APPENDIX_A["title"], size=22,
                   space_after=6.0, bottom=BOTTOM)
    y = sheet.para(MARGIN, y, CONTENT_W, content.APPENDIX_A["intro"], size=9.8, leading=15.6,
                   color="ink_soft", space_after=12.0, bottom=BOTTOM, tag="appendix-a")
    for i, (principle, check) in enumerate(zip(content.PRINCIPLES, content.APPENDIX_A["checks"])):
        sheet.text_at(MARGIN, y, "{:02d}".format(i + 1), 13.0, D.FONT_BOLD, "accent")
        sheet.text_at(MARGIN + 22, y, principle, 10.8, D.FONT_BOLD, "ink")
        sheet.text_at(MARGIN + 22, y - 13.0, "自检：" + check, 8.8, D.FONT_REGULAR, "muted")
        y -= 36.0
    sheet.para(MARGIN, y - 2, CONTENT_W, content.APPENDIX_A["closing"], size=10.0, leading=15.0,
               color="ink_soft", bottom=BOTTOM, tag="appendix-a-close")
    strip_top = D.TRIM_H - 202 * mm
    sheet.text_at(MARGIN, strip_top, content.APPENDIX_A["scenes_title"], 9.6, D.FONT_BOLD, "ink")
    sheet.rule(MARGIN, D.TRIM_W - MARGIN, strip_top - 4.0, 0.5, "line")
    card_w = (CONTENT_W - 12 * mm) / 3
    for i, (when, note) in enumerate(content.APPENDIX_A["scenes"]):
        x = MARGIN + i * (card_w + 6 * mm)
        top = strip_top - 9.0
        sheet.rect(x, top - 26 * mm, card_w, 26 * mm, fill="tint")
        sheet.text_at(x + 3.4 * mm, top - 8 * mm, when, 10.6, D.FONT_BOLD, "ink")
        sheet.para(x + 3.4 * mm, top - 13 * mm, card_w - 6.8 * mm, note, size=8.2, leading=11.4,
                   color="ink_soft", bottom=18.0, tag="appendix-a-scene")
    c = sheet.c
    key = "pg{:02d}".format(no)
    c.bookmarkPage(key)
    c.addOutlineEntry("附录 A　写作检查清单", key, 0)
    return no + 1


def page_appendix_b(sheet, no, prev_key=None):
    page_chrome(sheet, "附录 B　术语与禁用词", no)
    y = head_y()
    sheet.text_at(MARGIN, y, "附录 B", 9.0, D.FONT_BOLD, "accent")
    y = sheet.para(MARGIN, y - 22, CONTENT_W, content.APPENDIX_B["title"], size=22,
                   space_after=6.0, bottom=BOTTOM)
    y = sheet.para(MARGIN, y, CONTENT_W, content.APPENDIX_B["intro"], size=9.8, leading=15.6,
                   color="ink_soft", space_after=10.0, bottom=BOTTOM, tag="appendix-b")
    for group in content.APPENDIX_B["groups"]:
        sheet.text_at(MARGIN, y, group["h"], 10.5, D.FONT_BOLD, "ink")
        y -= 4.0
        sheet.rule(MARGIN, D.TRIM_W - MARGIN, y, 0.6, "line")
        y -= 12.0
        for term, note in group["rows"]:
            sheet.para(MARGIN, y, 52 * mm, term, size=9.0, leading=13.0, color="ink",
                       bottom=BOTTOM, tag="appendix-b-term")
            sheet.para(MARGIN + 56 * mm, y, CONTENT_W - 56 * mm, note, size=9.0, leading=13.0,
                       color="ink_soft", bottom=BOTTOM, tag="appendix-b-note")
            y -= 18.0
        y -= 12.0
    strip_top = D.TRIM_H - 214 * mm
    sheet.text_at(MARGIN, strip_top, content.APPENDIX_B["notes_title"], 9.6, D.FONT_BOLD, "ink")
    sheet.rule(MARGIN, D.TRIM_W - MARGIN, strip_top - 4.0, 0.5, "line")
    card_w = (CONTENT_W - 12 * mm) / 3
    for i, (head, note) in enumerate(content.APPENDIX_B["notes"]):
        x = MARGIN + i * (card_w + 6 * mm)
        top = strip_top - 9.0
        sheet.rect(x, top - 24 * mm, card_w, 24 * mm, fill="tint")
        sheet.text_at(x + 3.4 * mm, top - 8 * mm, head, 9.4, D.FONT_BOLD, "ink")
        sheet.para(x + 3.4 * mm, top - 13 * mm, card_w - 6.8 * mm, note, size=7.8, leading=10.8,
                   color="ink_soft", bottom=18.0, tag="appendix-b-note")
    c = sheet.c
    key = "pg{:02d}".format(no)
    c.bookmarkPage(key)
    c.addOutlineEntry("附录 B　术语与禁用词", key, 0)
    return no + 1


def page_version(sheet, no, prev_key=None):
    page_chrome(sheet, "版本记录", no)
    y = head_y()
    y = sheet.para(MARGIN, y, CONTENT_W, "版本记录", size=20, bottom=BOTTOM)
    y -= 8.0
    sheet.text_at(MARGIN, y, "版本", 8.5, D.FONT_BOLD, "muted")
    sheet.text_at(MARGIN + 22 * mm, y, "日期", 8.5, D.FONT_BOLD, "muted")
    sheet.text_at(MARGIN + 50 * mm, y, "变更", 8.5, D.FONT_BOLD, "muted")
    sheet.rule(MARGIN, D.TRIM_W - MARGIN, y - 5, 0.6, "line")
    y -= 18.0
    for ver, date, note in content.VERSION_LOG["rows"]:
        sheet.para(MARGIN, y, 20 * mm, ver, size=9.4, leading=14.0, color="ink", bottom=BOTTOM,
                   tag="version")
        sheet.para(MARGIN + 22 * mm, y, 26 * mm, date, size=9.0, leading=14.0, color="ink_soft",
                   bottom=BOTTOM, tag="version")
        sheet.para(MARGIN + 50 * mm, y, CONTENT_W - 50 * mm, note, size=9.0, leading=14.0,
                   color="ink_soft", bottom=BOTTOM, tag="version")
        y -= 30.0
    y -= 8.0
    sheet.text_at(MARGIN, y, "交付文件", 9.5, D.FONT_BOLD, "muted")
    y -= 16.0
    files = [
        "pdf/manual-screen.pdf　屏幕版，带书签与可点击目录，RGB",
        "pdf/manual-print.pdf　印刷版，CMYK，216 × 303 mm（含 3 mm 出血）",
        "pdf/card-screen.pdf　速查卡屏幕版，A4 双面两页",
        "pdf/card-print.pdf　速查卡印刷版，CMYK，含 3 mm 出血",
        "docx/manual-source.docx　手册可编辑源文件（段落样式 + 品牌名字符样式）",
        "docx/card-source.docx　速查卡可编辑源文件",
    ]
    y = sheet.bullets(MARGIN, y, CONTENT_W, files, size=8.6, leading=13.2, gap=4.0,
                      bottom=BOTTOM, tag="version-files")
    c = sheet.c
    key = "pg{:02d}".format(no)
    c.bookmarkPage(key)
    c.addOutlineEntry("版本记录", key, 0)
    return no + 1


def page_backcover(sheet, no, prev_key=None):
    sheet.rect(0, 0, D.TRIM_W, D.TRIM_H, fill="ink", full_bleed=True)
    sheet.text_at(MARGIN, D.TRIM_H - 120 * mm, content.BACKCOVER["brand"].format(brand=sheet.brand),
                  22, D.FONT_BOLD, "paper")
    sheet.rule(MARGIN, MARGIN + 26 * mm, D.TRIM_H - 128 * mm, 1.4, "accent")
    sheet.text_at(MARGIN, D.TRIM_H - 142 * mm, content.BACKCOVER["tagline"], 13, D.FONT_REGULAR,
                  "paper")
    sheet.text_at(MARGIN, D.TRIM_H - 154 * mm, content.BACKCOVER["line"], 9.5, D.FONT_REGULAR,
                  "paper")
    sheet.text_at(MARGIN, 30 * mm, content.BACKCOVER["foot"], 8.4, D.FONT_REGULAR, "paper")
    c = sheet.c
    c.bookmarkPage("pg32")
    c.addOutlineEntry("封底", "pg32", 0)
    return no + 1


# ---------------- 组装 ----------------

def load_brand():
    with open(BRAND_FILE, encoding="utf-8") as fh:
        return json.load(fh)


def build(out_path, mode, build_dir):
    D.register_fonts(FONT_DIR)
    cfg = load_brand()
    brand, version = cfg["brand_name"], cfg["version"]
    bleed = D.BLEED if mode == "cmyk" else 0.0
    media_w = D.TRIM_W + 2 * bleed
    media_h = D.TRIM_H + 2 * bleed
    ctx = {
        "mode": mode,
        "bleed": bleed,
        "brand": brand,
        "version": version,
        "palette": D.Palette(mode),
    }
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
    c.setTitle("{}　{}".format(content.META["title"], version))
    c.setAuthor("品牌与内容团队")
    c.setSubject("{} 语气指南：A4 手册排版".format(brand))
    c.setCreator("build_manual.py")
    c.setKeywords("语气指南, 品牌规范, A4, 手册")

    pages = []
    no = 1

    def emit(fn, args, label):
        nonlocal no
        sheet = Sheet(c, ctx, "pg{:02d}".format(no))
        fn(sheet, *args)
        crop_marks(sheet)
        c.showPage()
        pages.append({"id": label, "page": no})
        no += 1

    emit(page_cover, (no,), "cover")
    emit(page_colophon, (no,), "colophon")
    emit(page_toc, (no,), "toc")
    emit(page_preface, (no,), "preface")
    for chapter in content.CHAPTERS:
        emit(page_chapter_opener, (chapter, no, None), "opener-" + chapter["num"])
        emit(page_chapter_body, (chapter, no, None), "body-" + chapter["num"])
        emit(page_chapter_compare, (chapter, no, None), "compare-" + chapter["num"])
        emit(page_chapter_checklist, (chapter, no, None), "checklist-" + chapter["num"])
    emit(page_appendix_a, (no,), "appendix-a")
    emit(page_appendix_b, (no,), "appendix-b")
    emit(page_version, (no,), "version")
    emit(page_backcover, (no,), "backcover")

    c.showOutline()

    c.save()


    outline = [
        {"level": 0, "title": "封面", "page": 1},
        {"level": 0, "title": "出版信息", "page": 2},
        {"level": 0, "title": "目录", "page": 3},
        {"level": 0, "title": "前言", "page": 4},
    ]
    for i, ch in enumerate(content.CHAPTERS):
        base = CHAPTER_PAGES[i]
        outline.append({"level": 0, "title": "第{}章　{}".format(ch["num"], ch["title"]), "page": base})
        outline.append({"level": 1, "title": "导语与三条要点", "page": base})
        outline.append({"level": 1, "title": "正文", "page": base + 1})
        outline.append({"level": 1, "title": "是 / 不是 对照", "page": base + 2})
        outline.append({"level": 1, "title": "落地清单", "page": base + 3})
    outline += [
        {"level": 0, "title": "附录 A　写作检查清单", "page": APPENDIX_A_PAGE},
        {"level": 0, "title": "附录 B　术语与禁用词", "page": APPENDIX_B_PAGE},
        {"level": 0, "title": "版本记录", "page": VERSION_PAGE},
        {"level": 0, "title": "封底", "page": 32},
    ]
    manifest = {
        "mode": mode,
        "brand": brand,
        "version": version,
        "page_count": no - 1,
        "pages": [{"id": label, "page": page} for label, page in pages],
        "toc": [{"title": t, "page": p} for t, p in TOC_ROWS],
        "outline": outline,
        "chapter_pages": CHAPTER_PAGES,
        "file": os.path.basename(out_path),
    }
    os.makedirs(build_dir, exist_ok=True)
    with open(os.path.join(build_dir, "manifest-{}.json".format(mode)), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
    return manifest


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "pdf"
    mode = sys.argv[2] if len(sys.argv) > 2 else "rgb"
    os.makedirs(out_dir, exist_ok=True)
    name = "manual-screen.pdf" if mode == "rgb" else "manual-print.pdf"
    m = build(os.path.join(out_dir, name), mode, os.path.join(ROOT, "build"))
    print("built", name, "pages:", m["page_count"])
