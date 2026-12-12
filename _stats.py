from docx import Document
import re
for path in (r'E:\AI接单\Clawhunt\delivery\work\2679\docx\manual-source.docx', r'E:\AI接单\Clawhunt\delivery\work\2679\docx\card-source.docx'):
    d=Document(path)
    text=''.join(p.text for p in d.paragraphs)
    cells=''.join(c.text for t in d.tables for r in t.rows for c in r.cells)
    paras=len(d.paragraphs)
    allchars=len(re.sub(r'\s','',text+cells))
    print(path.split(chr(92))[-1],'paras',paras,'tables',len(d.tables),'chars',allchars)