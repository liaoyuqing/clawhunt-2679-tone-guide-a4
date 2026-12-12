"""PDF 排版基础：中英混排断行（含标点避头尾）、段落绘制、页眉页脚与印前标记。"""

import re

from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics

import design as D

FORBID_LINE_START = "，。、；：？！）】》」』”’…·,.;:?!)]}%”〞"
FORBID_LINE_END = "（【《「『“‘([{“"

UNIT_RE = re.compile(r"([A-Za-z0-9][A-Za-z0-9\-_.\/:]*)|([ \t]+)|(.)", re.S)


class LayoutOverflow(Exception):
    """内容超出页面可用高度：宁可报错，也不把文字排版到页脚之外。"""


def measure(text, font, size):
    return pdfmetrics.stringWidth(text, font, size)


def split_units(text):
    """拆成断行单元：中文按字，英文与数字按词（含小数点、千分位）。"""
    units = []
    for m in UNIT_RE.finditer(text):
        word, spaces, other = m.group(1), m.group(2), m.group(3)
        if word is not None:
            units.append(word)
        elif spaces is not None:
            units.append(" ")
        else:
            units.append(other)
    return units


def wrap_runs(runs, size, width, first_width=None):
    """把若干文本段（文本、字体、颜色）折成行；返回 [[(text, font, color), ...], ...]。"""
    limit = width if first_width is None else first_width
    units = []
    for text, font, color in runs:
        for unit in split_units(text):
            units.append((unit, font, color, measure(unit, font, size)))

    lines = []
    cur = []
    cur_w = 0.0

    def flush(limit_after):
        nonlocal cur, cur_w, limit
        while cur and cur[-1][0] == " ":
            cur_w -= cur.pop()[3]
        lines.append([(u[0], u[1], u[2]) for u in cur])
        cur = []
        cur_w = 0.0
        limit = limit_after

    for unit in units:
        text, font, color, w = unit
        if text == " " and not cur:
            continue
        if cur_w + w <= limit + 0.01:
            cur.append(unit)
            cur_w += w
            continue
        if not cur:
            cur.append(unit)
            cur_w += w
            continue
        # 避头：标点不出现在行首，允许轻微挤压
        if text[0] in FORBID_LINE_START and cur_w + w <= limit + 0.6 * size:
            cur.append(unit)
            cur_w += w
            continue
        # 避尾：开引号、开括号不留行尾，把上一个单元带到下一行
        if len(cur) > 1 and cur[-1][0] in FORBID_LINE_END:
            tail = cur.pop()
            shell = cur
            lines.append([(u[0], u[1], u[2]) for u in shell])
            cur = [tail, unit]
            cur_w = tail[3] + w
            limit = width
            continue
        flush(width)
        cur.append(unit)
        cur_w += w

    if cur:
        while cur and cur[-1][0] == " ":
            cur.pop()
        lines.append([(u[0], u[1], u[2]) for u in cur])
    return lines


class Sheet:
    """一页的绘制上下文：坐标以裁切线内（trim box）为准，印刷模式统一加出血偏移。"""

    def __init__(self, canvas, ctx, page_key):
        self.c = canvas
        self.ctx = ctx
        self.key = page_key
        self.off = ctx["bleed"] if ctx["mode"] == "cmyk" else 0.0
        self.brand = ctx["brand"]
        self.version = ctx["version"]
        self.pal = ctx["palette"]

    # ---------- 坐标与基本图形 ----------
    def X(self, x):
        return x + self.off

    def Y(self, y):
        return y + self.off

    def rect(self, x, y, w, h, fill=None, stroke=None, lw=0.5, full_bleed=False):
        if full_bleed:
            b = self.ctx["bleed"]
            x, y, w, h = x - b, y - b, w + 2 * b, h + 2 * b
        c = self.c
        c.saveState()
        if fill is not None:
            c.setFillColor(self.pal(fill))
        if stroke is not None:
            c.setStrokeColor(self.pal(stroke))
            c.setLineWidth(lw)
        c.rect(self.X(x), self.Y(y), w, h, fill=1 if fill is not None else 0,
               stroke=1 if stroke is not None else 0)
        c.restoreState()

    def rule(self, x1, x2, y, lw=0.5, color="line"):
        c = self.c
        c.saveState()
        c.setStrokeColor(self.pal(color))
        c.setLineWidth(lw)
        c.line(self.X(x1), self.Y(y), self.X(x2), self.Y(y))
        c.restoreState()

    def vline(self, x, y1, y2, lw=0.5, color="line"):
        c = self.c
        c.saveState()
        c.setStrokeColor(self.pal(color))
        c.setLineWidth(lw)
        c.line(self.X(x), self.Y(y1), self.X(x), self.Y(y2))
        c.restoreState()

    # ---------- 文字 ----------
    def runs_at(self, x, y, runs, size, align="left", width=None):
        """在基线 y 处画一行文本；align=right/center 时需要给 width。"""
        c = self.c
        total = sum(measure(t, f, size) for t, f, _ in runs)
        start = x
        if align == "right":
            start = (x - total) if width is None else (x + width - total)
        elif align == "center":
            start = (x - total / 2.0) if width is None else (x + (width - total) / 2.0)
        cx = start
        for text, font, color in runs:
            c.saveState()
            c.setFont(font, size)
            c.setFillColor(self.pal(color))
            c.drawString(self.X(cx), self.Y(y), text)
            c.restoreState()
            cx += measure(text, font, size)
        return total

    def text_at(self, x, y, text, size=10.5, font=D.FONT_REGULAR, color="text",
                align="left", width=None):
        return self.runs_at(x, y, [(text, font, color)], size, align, width)

    def para(self, x, y, width, text_or_runs, size=D.BODY_SIZE, leading=D.BODY_LEADING,
             color="text", first_indent=0.0, space_before=0.0, space_after=0.0,
             align="left", bottom=85.0, tag=""):
        """排一段文字，返回下一段的基线位置。可用高度不足时抛出 LayoutOverflow。"""
        if isinstance(text_or_runs, str):
            runs = [(text_or_runs, D.FONT_REGULAR, color)]
        else:
            runs = text_or_runs
        y = y - space_before
        first_w = width - first_indent
        lines = wrap_runs(runs, size, width, first_width=first_w)
        last_y = y
        for i, line in enumerate(lines):
            lx = x + (first_indent if i == 0 else 0.0)
            lw = first_w if i == 0 else width
            self.runs_at(lx, y, line, size, align=align, width=lw)
            last_y = y
            y -= leading
        if last_y < bottom:
            raise LayoutOverflow("page {}: paragraph runs below the bottom margin ({})".format(self.key, tag))
        return y - space_after

    def bullets(self, x, y, width, items, size=D.BODY_SIZE, leading=D.BODY_LEADING,
                marker="·", marker_color="accent", indent=1.6 * D.BODY_SIZE,
                gap=6.0, bottom=85.0, tag=""):
        """项目符号列表，返回下一段的基线。"""
        for item in items:
            self.text_at(x, y, marker, size * 0.9, D.FONT_BOLD, marker_color)
            y = self.para(x + indent, y, width - indent, item, size=size, leading=leading,
                          bottom=bottom, tag=tag)
            y -= gap
        return y + gap if items else y

    def numbered(self, x, y, width, items, size=D.BODY_SIZE, leading=D.BODY_LEADING,
                 gap=8.0, bottom=85.0, tag=""):
        """编号清单：序号用强调色、加粗，正文左对齐。"""
        num_w = 16.0
        for i, item in enumerate(items):
            self.text_at(x, y, "{:02d}".format(i + 1), size * 0.82, D.FONT_BOLD, "accent")
            y = self.para(x + num_w, y, width - num_w, item, size=size, leading=leading,
                          bottom=bottom, tag=tag)
            y -= gap
        return y + gap if items else y


def page_chrome(sheet, label, page_no, show_number=True):
    """页眉与页脚：左侧章节标签、右侧版本号、页脚品牌名与页码。"""
    c = sheet.c
    pal = sheet.pal
    top = D.TRIM_H - 18 * mm
    c.saveState()
    c.setFont(D.FONT_REGULAR, 7.8)
    c.setFillColor(pal("muted"))
    c.drawString(sheet.X(D.MARGIN_LEFT), sheet.Y(top), label)
    ver = "语气指南 {}".format(sheet.version)
    c.drawRightString(sheet.X(D.TRIM_W - D.MARGIN_RIGHT), sheet.Y(top), ver)
    c.restoreState()
    sheet.rule(D.MARGIN_LEFT, D.TRIM_W - D.MARGIN_RIGHT, top - 5.0, 0.6, "line")

    foot = 16 * mm
    sheet.rule(D.MARGIN_LEFT, D.TRIM_W - D.MARGIN_RIGHT, foot + 8.0, 0.4, "line")
    c.saveState()
    c.setFont(D.FONT_REGULAR, 7.6)
    c.setFillColor(pal("muted"))
    c.drawString(sheet.X(D.MARGIN_LEFT), sheet.Y(foot), sheet.brand)
    c.drawCentredString(sheet.X(D.TRIM_W / 2), sheet.Y(foot), "示例文案")
    if show_number:
        c.setFont(D.FONT_BOLD, 8.6)
        c.setFillColor(pal("ink"))
        c.drawRightString(sheet.X(D.TRIM_W - D.MARGIN_RIGHT), sheet.Y(foot),
                          "{:02d}".format(page_no))
    c.restoreState()


def crop_marks(sheet):
    """印刷版四角裁切标记：短线落在出血区，指向裁切线。"""
    if sheet.ctx["mode"] != "cmyk":
        return
    c = sheet.c
    L = 8.0
    gap = 1.0
    c.saveState()
    W, H = D.TRIM_W, D.TRIM_H
    segs = []
    for x in (0, W):
        for y in (0, H):
            xs = -1 if x == 0 else 1
            ys = -1 if y == 0 else 1
            segs.append(((x + xs * gap, y), (x + xs * (gap + L), y)))
            segs.append(((x, y + ys * gap), (x, y + ys * (gap + L))))
    # 先画浅色衬底，保证标记压在深色出血块上仍然可见
    c.setStrokeColor(sheet.pal("paper"))
    c.setLineWidth(1.6)
    for (x1, y1), (x2, y2) in segs:
        c.line(sheet.X(x1), sheet.Y(y1), sheet.X(x2), sheet.Y(y2))
    c.setStrokeColor(sheet.pal("text"))
    c.setLineWidth(0.4)
    for (x1, y1), (x2, y2) in segs:
        c.line(sheet.X(x1), sheet.Y(y1), sheet.X(x2), sheet.Y(y2))
    c.restoreState()
