from pypdf import PdfReader
PT = 72.0 / 25.4
r = PdfReader("pdf/manual-print.pdf"); p = r.pages[0]
size = (round(float(p.mediabox.width) / PT, 2), round(float(p.mediabox.height) / PT, 2))
edges = (round(float(p.trimbox.left) / PT, 2),
         round(float(p.mediabox.width - p.trimbox.right) / PT, 2),
         round(float(p.mediabox.height - p.trimbox.top) / PT, 2),
         round(float(p.trimbox.bottom) / PT, 2))
ops = {"rgb": 0, "cmyk": 0}
for page in r.pages:
    data = page.get_contents().get_data()
    ops["rgb"] += data.count(b" rg") + data.count(b" RG")
    ops["cmyk"] += data.count(b" k") + data.count(b" K")
print(size, edges, ops)
assert abs(size[0] - 216) < .2 and abs(size[1] - 303) < .2
assert all(abs(e - 3.0) < .05 for e in edges) and ops["rgb"] == 0 and ops["cmyk"] > 0
