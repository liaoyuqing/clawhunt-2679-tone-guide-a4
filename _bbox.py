import os
from pypdf import PdfReader
base=os.path.join(r'E:\AI接单\Clawhunt\delivery\work\2679','pdf')
for f in ['manual-screen.pdf','manual-print.pdf','card-screen.pdf','card-print.pdf']:
    r=PdfReader(os.path.join(base,f))
    b=r.pages[0].mediabox
    w=round(float(b.width)/72*25.4,1); h=round(float(b.height)/72*25.4,1)
    print(f, len(r.pages), w, h, 'portrait' if h>w else 'landscape')