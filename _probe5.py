from docx import Document
def stats(path):
    doc=Document(path)
    runs=[r for p in doc.paragraphs for r in p.runs]
    for t in doc.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs: runs.extend(p.runs)
    styled=[r for r in runs if r.style is not None and r.style.name=='品牌名']
    hits=[r for r in runs if '会员空间平台' in r.text]
    print(path.split(chr(92))[-1],'runs',len(runs),'styled',len(styled),'hits',len(hits),'styled_hits',len([r for r in styled if '会员空间平台' in r.text]))
stats(r'E:\AI接单\Clawhunt\delivery\work\2679\docx\manual-source.docx')
stats(r'E:\AI接单\Clawhunt\delivery\work\2679\docx\card-source.docx')