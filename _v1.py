from pypdf import PdfReader
for f in ("pdf/manual-screen.pdf", "pdf/manual-print.pdf", "pdf/card-screen.pdf", "pdf/card-print.pdf"):
    r = PdfReader(f); b = r.pages[0].mediabox
    w, h = round(float(b.width) / 72 * 25.4, 1), round(float(b.height) / 72 * 25.4, 1)
    print(f, len(r.pages), w, h, "portrait" if h > w else "LANDSCAPE")
# 实测：32/32/2/2 页；210.0x297.0 / 216.0x303.0 / 210.0x297.0 / 216.0x303.0；四行均 portrait
