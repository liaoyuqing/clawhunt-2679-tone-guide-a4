"""把印前检查的真实输出存为 evidence/preflight.txt 与 preflight.png。"""

import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
EVID = os.path.join(ROOT, "evidence")
FONT = r"C:\Windows\Fonts\NotoSansSC-VF.ttf"


def capture():
    out = subprocess.run([sys.executable, "preflight.py"], cwd=SRC, capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    assert out.returncode == 0, out.stderr[-800:]
    text = out.stdout
    os.makedirs(EVID, exist_ok=True)
    txt = os.path.join(EVID, "preflight.txt")
    with open(txt, "w", encoding="utf-8") as fh:
        fh.write("$ python src/preflight.py\n" + text)
    return txt, text


def draw(text, path):
    title = "印前检查 · python src/preflight.py"
    font = ImageFont.truetype(FONT, 20)
    small = ImageFont.truetype(FONT, 15)
    lines = ["$ python src/preflight.py"] + text.rstrip("\n").split("\n")
    pad, lh = 26, 30
    width = 1240
    height = 76 + pad * 2 + lh * len(lines)
    img = Image.new("RGB", (width, height), "#111827")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, 54], fill="#1F2A44")
    d.text((20, 16), title, font=small, fill="#F4F6F8")
    d.text((width - 120, 16), "evidence", font=small, fill="#8FA0B4")
    y = 74
    for line in lines:
        color = "#E4572E" if line.startswith("判定") else "#D7DEE6"
        if line.startswith("文件:"):
            color = "#9AE6B4"
        d.text((pad, y), line, font=font, fill=color)
        y += lh
    img.save(path)


if __name__ == "__main__":
    txt, text = capture()
    png = os.path.join(EVID, "preflight.png")
    draw(text, png)
    print("saved", txt, png)
