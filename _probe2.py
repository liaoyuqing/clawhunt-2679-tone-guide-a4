import fitz, zipfile, re
d=fitz.open(r'E:\AI接单\Clawhunt\delivery\work\2679\pdf\manual-print.pdf')
rgb=cmyk=gray=0
for p in d:
    for dr in p.get_drawings():
        for key in ('color','fill'):
            c=dr.get(key)
            if not c: continue
            n=len(c)
            if n==3: rgb+=1
            elif n==4: cmyk+=1
            elif n==1: gray+=1
print('drawings rgb',rgb,'cmyk',cmyk,'gray',gray)
z=zipfile.ZipFile(r'E:\AI接单\Clawhunt\delivery\work\2679\docx\manual-source.docx')
xml=z.read('word/document.xml').decode('utf-8')
runs=re.findall(r'<w:r\b(?:(?!</w:r>).)*?</w:r>', xml, re.S)
brand=[r for r in runs if 'w:rStyle' in r and '会员空间平台' in r]
print('brand_runs', len(brand))
print('brand_style_vals', set(re.findall(r'w:rStyle w:val="([^"]+)"', ''.join(brand))))