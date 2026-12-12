from docx import Document
def runs(doc):
    out = [r for p in doc.paragraphs for r in p.runs]
    for t in doc.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    out.extend(p.runs)
    return out
for path in ("docx/manual-source.docx", "docx/card-source.docx"):
    rs = runs(Document(path))
    styled = [r for r in rs if r.style is not None and r.style.name == "品牌名"]
    print(path, "runs", len(rs), "brand_text", sum("会员空间平台" in r.text for r in rs),
          "styled_brand", sum("会员空间平台" in r.text for r in styled))
# 实测 manual: runs 505 brand_text 6 styled_brand 3；card: runs 90 brand_text 1 styled_brand 1
