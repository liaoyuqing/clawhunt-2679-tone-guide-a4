from docx import Document
doc=Document(r'E:\AI接单\Clawhunt\delivery\work\2679\docx\manual-source.docx')
runs=[run for p in doc.paragraphs for run in p.runs]
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                runs.extend(p.runs)
styled=[x for x in runs if x.style is not None and x.style.name=='品牌名']
print('styled_runs',len(styled),[x.text for x in styled])
print('text_count', sum(1 for x in runs if '会员空间平台' in x.text))