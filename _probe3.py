import re
from pypdf import PdfReader
r=PdfReader(r'E:\AI接单\Clawhunt\delivery\work\2679\pdf\manual-print.pdf')
rgb={b' rg':0,b' RG':0}; cmyk={b' k':0,b' K':0}
PT=72/25.4
p=r.pages[0]
print('boxes',[round(float(v)/PT,2) for v in (p.trimbox.left,p.trimbox.bottom,p.trimbox.right,p.trimbox.top)])
tot={}
for page in r.pages:
    data=page.get_contents().get_data()
    stripped=re.sub(rb'\((?:\\.|[^()\\])*\)', b' ', data)
    stripped=re.sub(rb'<[0-9A-Fa-f\s]*>', b' ', stripped)
    for op in (b'rg',b'RG',b'k',b'K'):
        n=len(re.findall(rb'(?<![A-Za-z0-9])'+op+rb'(?![A-Za-z0-9])', stripped))
        tot[op.decode()]=tot.get(op.decode(),0)+n
print('ops',tot)
from docx import Document
doc=Document(r'E:\AI接单\Clawhunt\delivery\work\2679\docx\manual-source.docx')
runs=[run for p in doc.paragraphs for run in p.runs]
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                runs.extend(p.runs)
brand=[x for x in runs if x.style is not None and x.style.name=='品牌名' and '会员空间平台' in x.text]
print('runs',len(runs),'brand_runs',len(brand))