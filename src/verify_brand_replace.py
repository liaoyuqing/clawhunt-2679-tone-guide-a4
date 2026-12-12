"""验证品牌名可通过字符样式一次性替换：对副本执行替换并渲染前后对照。"""

import os
import shutil
import subprocess
import sys

import fitz
from PIL import Image

import set_brand

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCX = os.path.join(ROOT, "docx", "manual-source.docx")
BUILD = os.path.join(ROOT, "build")
EVID = os.path.join(ROOT, "evidence")
QA = os.path.join(EVID, "qa")
SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.exe"
NEW_NAME = "示例品牌"


def to_pdf(docx_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    subprocess.run([SOFFICE, "--headless", "--convert-to", "pdf", "--outdir", out_dir, docx_path],
                   check=True, capture_output=True)
    return os.path.join(out_dir, os.path.splitext(os.path.basename(docx_path))[0] + ".pdf")


def top_crop(pdf_path, zoom=1.45, crop_h=760):
    doc = fitz.open(pdf_path)
    pix = doc[0].get_pixmap(matrix=fitz.Matrix(zoom, zoom))
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    return img.crop((0, 0, img.width, min(crop_h, img.height)))


def main():
    os.makedirs(BUILD, exist_ok=True)
    os.makedirs(QA, exist_ok=True)
    before_docx = DOCX
    before_pdf = to_pdf(before_docx, os.path.join(BUILD, "brand-demo", "before"))

    demo = os.path.join(BUILD, "brand-demo", "after", "manual-source.docx")
    os.makedirs(os.path.dirname(demo), exist_ok=True)
    shutil.copyfile(before_docx, demo)
    replaced = set_brand.update_docx(demo, NEW_NAME)
    after_pdf = to_pdf(demo, os.path.join(BUILD, "brand-demo", "after"))

    before = top_crop(before_pdf)
    after = top_crop(after_pdf)
    width = max(before.width, after.width)
    gap = 16
    canvas = Image.new("RGB", (width, before.height + after.height + gap), "#E9EDF2")
    canvas.paste(before, (0, 0))
    canvas.paste(after, (0, before.height + gap))
    dest = os.path.join(QA, "brand-replace-before-after.png")
    canvas.save(dest)
    print("替换 run 数:", replaced)
    print("对照图:", dest)


if __name__ == "__main__":
    main()
