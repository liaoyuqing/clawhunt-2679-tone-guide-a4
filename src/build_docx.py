"""生成可编辑 DOCX 源文件：手册与速查卡，使用段落样式与品牌名字符样式。"""

import json
import os
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt, RGBColor

import content
import design as D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAND_FILE = os.path.join(ROOT, "config", "brand.json")
OUT_DIR = os.path.join(ROOT, "docx")


def load_brand():
    with open(BRAND_FILE, encoding="utf-8") as fh:
        return json.load(fh)


def set_cell_font(cell, size=9, bold=False):
    for p in cell.paragraphs:
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        for r in p.runs:
            r.font.size = Pt(size)
            r.font.bold = bold


def add_field(paragraph, instr, fallback=""):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr_el = OxmlElement("w:instrText")
    instr_el.set(qn("xml:space"), "preserve")
    instr_el.text = instr
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    txt = OxmlElement("w:t")
    txt.text = fallback
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr_el)
    run._r.append(sep)
    run._r.append(txt)
    run._r.append(end)
    return run


def build_styles(doc, brand):
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Noto Sans SC"
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Noto Sans SC")
    normal.paragraph_format.line_spacing = 1.75
    normal.paragraph_format.space_after = Pt(8)

    for name, size, color, before, after in (
        ("Heading 1", 22, D.HEX_TOKENS["ink"], 18, 10),
        ("Heading 2", 14, D.HEX_TOKENS["ink"], 14, 6),
        ("Heading 3", 11.5, D.HEX_TOKENS["ink_soft"], 10, 4),
    ):
        st = styles[name]
        st.font.name = "Noto Sans SC"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor.from_string(color)
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.line_spacing = 1.35
        st.paragraph_format.keep_with_next = True
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Noto Sans SC")

    def add_para_style(name, size, color, line, before, after, indent=0, bold=False):
        st = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        st.base_style = styles["Normal"]
        st.font.name = "Noto Sans SC"
        st.font.size = Pt(size)
        st.font.bold = bold
        st.font.color.rgb = RGBColor.from_string(color)
        st.paragraph_format.line_spacing = line
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.first_line_indent = Cm(indent)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Noto Sans SC")
        return st

    add_para_style("正文 中文", 10.5, D.HEX_TOKENS["text"], 1.75, 0, 8, indent=0.74)
    add_para_style("导语", 12, D.HEX_TOKENS["ink_soft"], 1.7, 0, 12)
    add_para_style("清单项", 10.5, D.HEX_TOKENS["text"], 1.6, 0, 6)
    add_para_style("说明", 8.5, D.HEX_TOKENS["muted"], 1.5, 4, 4)
    add_para_style("引文", 12.5, D.HEX_TOKENS["ink"], 1.6, 8, 8, bold=True)

    tv = styles.add_style("表格文字", WD_STYLE_TYPE.PARAGRAPH)
    tv.base_style = styles["Normal"]
    tv.font.name = "Noto Sans SC"
    tv.font.size = Pt(9)
    tv.paragraph_format.line_spacing = 1.35
    tv.paragraph_format.space_after = Pt(2)

    brand_style = styles.add_style("品牌名", WD_STYLE_TYPE.CHARACTER)
    brand_style.font.name = "Noto Sans SC"
    brand_style.font.bold = True
    brand_style.font.color.rgb = RGBColor.from_string(D.HEX_TOKENS["ink"])
    brand_style.element.rPr.rFonts.set(qn("w:eastAsia"), "Noto Sans SC")


def setup_page(doc):
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.left_margin = Mm(24)
    sec.right_margin = Mm(24)
    sec.top_margin = Mm(28)
    sec.bottom_margin = Mm(30)
    return sec


def add_footer(section, brand):
    footer = section.footer
    p = footer.paragraphs[0]
    p.text = ""
    p.paragraph_format.tab_stops.add_tab_stop(Mm(162), 2)
    run = p.add_run(brand)
    run.style = "品牌名"
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor.from_string(D.HEX_TOKENS["muted"])
    p.add_run("\t")
    add_field(p, " PAGE ", "1")
    for r in p.runs:
        r.font.size = Pt(8)
    header = section.header
    hp = header.paragraphs[0]
    hp.text = ""
    lead = hp.add_run("语气指南　")
    lead.font.size = Pt(8)
    lead.font.color.rgb = RGBColor.from_string(D.HEX_TOKENS["muted"])
    hr = hp.add_run(brand)
    hr.style = "品牌名"
    hr.font.size = Pt(8)
    hr.font.color.rgb = RGBColor.from_string(D.HEX_TOKENS["muted"])


def brand_runs(par, text, brand, size=None, bold=False):
    """把文本中的品牌名替换为带“品牌名”字符样式的 run。"""
    remaining = text
    while True:
        idx = remaining.find(brand)
        if idx < 0:
            if remaining:
                par.add_run(remaining)
            break
        if idx > 0:
            par.add_run(remaining[:idx])
        run = par.add_run(brand)
        run.style = "品牌名"
        remaining = remaining[idx + len(brand):]


def normalize_brand_runs(doc, brand):
    """把任何仍与上下文同 run 的品牌名拆成独立的“品牌名”字符样式 run。"""
    for par in iter_paragraphs(doc):
        runs = list(par.runs)
        if not any(brand in r.text and (r.style is None or r.style.name != "品牌名") for r in runs):
            continue
        rebuilt = []
        for r in runs:
            if brand not in r.text or (r.style is not None and r.style.name == "品牌名"):
                rebuilt.append((r.text, r.style.name if r.style is not None else None))
                continue
            head, _, tail = r.text.partition(brand)
            if head:
                rebuilt.append((head, r.style.name if r.style is not None else None))
            rebuilt.append((brand, "品牌名"))
            if tail:
                rebuilt.append((tail, r.style.name if r.style is not None else None))
        for r in runs:
            r._element.getparent().remove(r._element)
        for text, style in rebuilt:
            run = par.add_run(text)
            if style:
                try:
                    run.style = style
                except Exception:
                    pass


def iter_paragraphs(doc):
    for par in doc.paragraphs:
        yield par
    for table_ in doc.tables:
        for row in table_.rows:
            for cell in row.cells:
                for par in cell.paragraphs:
                    yield par


def para(doc, text, style="正文 中文", brand=None, align=None):
    p = doc.add_paragraph(style=style)
    if brand:
        brand_runs(p, text, brand)
    else:
        p.add_run(text)
    if align is not None:
        p.alignment = align
    return p


def table(doc, header, rows, widths=None, head_fill="1F2A44", brand=None):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, text in enumerate(header):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.style = "表格文字"
        run = p.add_run(text)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        tc_pr = hdr[i]._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), head_fill)
        tc_pr.append(shd)
    for row in rows:
        cells = t.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.style = "表格文字"
            if brand:
                brand_runs(p, text, brand)
            else:
                p.add_run(text)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    return t


def build_manual(cfg):
    brand = cfg["brand_name"]
    doc = Document()
    build_styles(doc, brand)
    sec = setup_page(doc)
    add_footer(sec, brand)

    doc.add_paragraph("品牌规范", style="说明")
    doc.add_paragraph(content.META["title"], style="Heading 1")
    doc.add_paragraph(content.META["subtitle"], style="导语")
    doc.add_paragraph("版本 {}　·　{}".format(cfg["version"], cfg["date"]), style="说明")
    _p = doc.add_paragraph(style="引文")
    brand_runs(_p, brand, brand)

    doc.add_page_break()
    doc.add_paragraph("出版信息", style="Heading 1")
    rows = [(label, content.fmt(value, brand)) for label, value in content.COLOPHON["rows"]]
    table(doc, ["项目", "内容"], rows, widths=[3.6, 12.4], brand=brand)
    para(doc, "正文为示例文案。定稿文字到位后，按段落样式替换正文即可，版式与页码无需改动。",
         style="说明")

    doc.add_page_break()
    doc.add_paragraph("目录", style="Heading 1")
    p = doc.add_paragraph(style="说明")
    p.add_run("目录为 Word 域，打开文档后按 F9 更新即可生成页码。")
    add_field(doc.add_paragraph(style="清单项"), ' TOC \\o "1-2" \\h \\z \\u ', "右键更新目录")

    doc.add_page_break()
    doc.add_paragraph(content.PREFACE["title"], style="Heading 1")
    para(doc, content.PREFACE["lead"], style="导语")
    for text in content.PREFACE["paras"]:
        para(doc, text, style="正文 中文")
    doc.add_paragraph(content.PREFACE["list_title"], style="Heading 2")
    for i, item in enumerate(content.PREFACE["list"], start=1):
        para(doc, "{}　{}".format(i, item), style="清单项")

    for ch in content.CHAPTERS:
        doc.add_page_break()
        doc.add_paragraph("第{}章　{}".format(ch["num"], ch["title"]), style="Heading 1")
        para(doc, ch["intro"], style="导语")
        doc.add_paragraph("本章要点", style="Heading 3")
        for i, point in enumerate(ch["points"], start=1):
            para(doc, "{}　{}".format(i, point), style="清单项")
        for sec_item in ch["sections"]:
            doc.add_paragraph(sec_item["h"], style="Heading 2")
            for text in sec_item["paras"]:
                para(doc, text, style="正文 中文")
            for bullet in sec_item.get("bullets", []):
                para(doc, "·　" + bullet, style="清单项")
        doc.add_paragraph("是 / 不是", style="Heading 2")
        para(doc, ch["compare"]["lead"], style="说明")
        table(doc, ["是", "不是"], [list(r) for r in ch["compare"]["rows"]], widths=[8.0, 8.0])
        if ch["compare"].get("tips"):
            doc.add_paragraph("改写的三个动作", style="Heading 3")
            for i, (head, note) in enumerate(ch["compare"]["tips"]):
                p = doc.add_paragraph(style="清单项")
                p.add_run("{:02d}　{}".format(i + 1, head))
                p2 = doc.add_paragraph(style="说明")
                p2.add_run(note)
        para(doc, ch["compare"]["note"], style="说明")
        doc.add_paragraph(ch["checklist"]["title"], style="Heading 2")
        for i, item in enumerate(ch["checklist"]["items"], start=1):
            para(doc, "{}　{}".format(i, item), style="清单项")
        para(doc, ch["checklist"]["closing"], style="引文")

    doc.add_page_break()
    doc.add_paragraph("附录 A　" + content.APPENDIX_A["title"], style="Heading 1")
    para(doc, content.APPENDIX_A["intro"], style="正文 中文")
    for i, (principle, check) in enumerate(zip(content.PRINCIPLES, content.APPENDIX_A["checks"]), start=1):
        p = doc.add_paragraph(style="清单项")
        p.add_run("{}　{}".format(i, principle)).font.bold = True
        para(doc, "自检：" + check, style="说明")
    para(doc, content.APPENDIX_A["closing"], style="正文 中文")

    doc.add_page_break()
    doc.add_paragraph("附录 B　" + content.APPENDIX_B["title"], style="Heading 1")
    para(doc, content.APPENDIX_B["intro"], style="正文 中文")
    for group in content.APPENDIX_B["groups"]:
        doc.add_paragraph(group["h"], style="Heading 2")
        table(doc, ["用词", "说明"], [list(r) for r in group["rows"]], widths=[5.4, 10.6])

    doc.add_page_break()
    doc.add_paragraph("版本记录", style="Heading 1")
    table(doc, ["版本", "日期", "变更"], [list(r) for r in content.VERSION_LOG["rows"]],
          widths=[2.2, 3.0, 10.8])
    doc.add_paragraph("交付文件", style="Heading 2")
    for item in (
        "pdf/manual-screen.pdf　屏幕版，带书签与可点击目录",
        "pdf/manual-print.pdf　印刷版，CMYK，含 3 mm 出血",
        "pdf/card-screen.pdf　速查卡屏幕版，A4 双面两页",
        "pdf/card-print.pdf　速查卡印刷版，CMYK，含 3 mm 出血",
        "docx/manual-source.docx　手册可编辑源文件",
        "docx/card-source.docx　速查卡可编辑源文件",
    ):
        para(doc, "·　" + item, style="清单项")

    normalize_brand_runs(doc, brand)
    out = os.path.join(OUT_DIR, "manual-source.docx")
    os.makedirs(OUT_DIR, exist_ok=True)
    doc.save(out)
    return out


def build_card(cfg):
    brand = cfg["brand_name"]
    doc = Document()
    build_styles(doc, brand)
    sec = setup_page(doc)
    card = content.CARD
    _p = doc.add_paragraph(style="说明")
    brand_runs(_p, brand + " · 品牌规范", brand)
    doc.add_paragraph(card["front"]["title"], style="Heading 1")
    doc.add_paragraph(card["front"]["subtitle"], style="导语")
    doc.add_paragraph("四个品牌个性关键词", style="Heading 2")
    for word, note in content.KEYWORDS:
        p = doc.add_paragraph(style="清单项")
        p.add_run(word + "　").font.bold = True
        p.add_run(note)
    doc.add_paragraph(card["front"]["pr_title"], style="Heading 2")
    for i, text in enumerate(content.PRINCIPLES, start=1):
        para(doc, "{}　{}".format(i, text), style="清单项")
    doc.add_paragraph(card["front"]["steps_title"], style="Heading 2")
    for num, text in card["front"]["steps"]:
        para(doc, "{}　{}".format(num, text), style="清单项")
    para(doc, card["front"]["foot"], style="说明")

    doc.add_page_break()
    doc.add_paragraph(card["back"]["title"], style="Heading 1")
    para(doc, card["back"]["subtitle"], style="导语")
    doc.add_paragraph(card["back"]["sections"][0][0], style="Heading 2")
    table(doc, ["禁用词", "处置"], [list(r) for r in content.CARD_BANNED], widths=[4.6, 11.4])
    doc.add_paragraph(card["back"]["sections"][1][0], style="Heading 2")
    for item in content.CARD_PUNCT:
        para(doc, "·　" + item, style="清单项")
    doc.add_paragraph(card["back"]["sections"][2][0], style="Heading 2")
    for item in content.CARD_BUTTONS:
        para(doc, "·　" + item, style="清单项")
    para(doc, card["back"]["foot"], style="说明")

    normalize_brand_runs(doc, brand)
    out = os.path.join(OUT_DIR, "card-source.docx")
    os.makedirs(OUT_DIR, exist_ok=True)
    doc.save(out)
    return out


if __name__ == "__main__":
    cfg = load_brand()
    m = build_manual(cfg)
    c = build_card(cfg)
    print("docx", m, c)