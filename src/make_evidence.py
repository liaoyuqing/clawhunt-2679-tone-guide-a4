"""生成取证图：逐页渲染、联系表、印刷版出血页、DOCX 转 PDF 页。"""

import os
import shutil
import subprocess
import sys

import fitz
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = os.path.join(ROOT, "pdf")
DOCX = os.path.join(ROOT, "docx")
EVID = os.path.join(ROOT, "evidence")
QA = os.path.join(EVID, "qa")
RENDER = os.path.join(EVID, "docx-render")
SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.exe"


def render_pdf_pages(path, prefix, pages, dpi=150):
    doc = fitz.open(path)
    out = []
    for i in pages:
        dest = os.path.join(QA, "{}-{:02d}.png".format(prefix, i + 1))
        doc[i].get_pixmap(dpi=dpi).save(dest)
        out.append(dest)
    return out


def contact_sheet(path, cols=4, dpi=60):
    doc = fitz.open(path)
    thumbs = []
    for i in range(doc.page_count):
        pix = doc[i].get_pixmap(dpi=dpi)
        thumbs.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
    w, h = thumbs[0].size
    gap, pad = 14, 20
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (pad * 2 + cols * w + (cols - 1) * gap,
                             pad * 2 + rows * h + (rows - 1) * gap), "#E9EDF2")
    for i, im in enumerate(thumbs):
        x = pad + (i % cols) * (w + gap)
        y = pad + (i // cols) * (h + gap)
        sheet.paste(im, (x, y))
    dest = os.path.join(QA, "contact-sheet.png")
    sheet.save(dest)
    return dest


def to_pdf(docx_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    subprocess.run([SOFFICE, "--headless", "--convert-to", "pdf", "--outdir", out_dir, docx_path],
                   check=True, capture_output=True)
    return os.path.join(out_dir, os.path.splitext(os.path.basename(docx_path))[0] + ".pdf")


def main():
    os.makedirs(QA, exist_ok=True)
    print(contact_sheet(os.path.join(PDF, "manual-screen.pdf")))
    for p in render_pdf_pages(os.path.join(PDF, "manual-screen.pdf"), "page", [0, 1, 2, 4, 5, 6, 7, 11, 28, 29, 30, 31]):
        print(p)
    for p in render_pdf_pages(os.path.join(PDF, "card-screen.pdf"), "card", [0, 1]):
        print(p)
    for p in render_pdf_pages(os.path.join(PDF, "manual-print.pdf"), "print-page", [4, 31]):
        print(p)
    for p in render_pdf_pages(os.path.join(PDF, "card-print.pdf"), "print-card", [0, 1]):
        print(p)
    manual = to_pdf(os.path.join(DOCX, "manual-source.docx"), RENDER)
    card = to_pdf(os.path.join(DOCX, "card-source.docx"), RENDER)
    for i, p in enumerate(render_pdf_pages(manual, "docx-page", [0, 3, 4], dpi=110), start=1):
        print(p)
    for i, p in enumerate(render_pdf_pages(card, "docx-card", [0, 1], dpi=110), start=1):
        print(p)
    print("manual docx pages:", fitz.open(manual).page_count)
    print("card docx pages:", fitz.open(card).page_count)


if __name__ == "__main__":
    main()
