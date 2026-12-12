import fitz
d=fitz.open(r'E:\AI接单\Clawhunt\delivery\work\2679\pdf\card-screen.pdf')
print(repr(d[0].get_text())[:1500])