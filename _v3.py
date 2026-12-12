import re
from pypdf import PdfReader
PT = 72.0 / 25.4
r = PdfReader("pdf/manual-print.pdf"); p = r.pages[0]
box = [round(float(v) / PT, 2) for v in (p.trimbox.left, p.trimbox.bottom, p.trimbox.right, p.trimbox.top)]
size = [round(float(p.mediabox.width) / PT, 2), round(float(p.mediabox.height) / PT, 2)]
bleed = [box[0], box[1], round(size[0] - box[2], 2), round(size[1] - box[3], 2)]
ops = {"rg": 0, "RG": 0, "k": 0, "K": 0}
for page in r.pages:
    data = page.get_contents().get_data()          # pypdf 已解压 Flate 流
    data = re.sub(rb"\((?:\\.|[^()\\])*\)", b" ", data)   # 抹掉字面串
    data = re.sub(rb"<[0-9A-Fa-f\s]*>", b" ", data)     # 抹掉十六进制串
    for op in ops:
        ops[op] += len(re.findall(rb"(?<![A-Za-z0-9])" + op.encode() + rb"(?![A-Za-z0-9])", data))
print("size", size, "trim", box, "bleed", bleed, "ops", ops)
assert size == [216.0, 303.0] and box == [3.0, 3.0, 213.0, 300.0]
assert bleed == [3.0, 3.0, 3.0, 3.0] and ops["rg"] == 0 and ops["RG"] == 0
assert ops["k"] + ops["K"] == 8492
