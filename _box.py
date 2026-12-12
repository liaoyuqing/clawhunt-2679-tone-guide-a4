import fitz
PT=72/25.4
d=fitz.open(r'E:\AI接单\Clawhunt\delivery\work\2679\pdf\manual-print.pdf')
p=d[0]
for name in ['rect','mediabox','cropbox','trimbox','bleedbox','artbox']:
    try:
        r=getattr(p,name)
        print(name, [round(v/PT,2) for v in (r.x0,r.y0,r.x1,r.y1)])
    except Exception as e:
        print(name,'ERR',e)