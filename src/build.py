"""一键重建：四份 PDF、两份 DOCX 与印前检查。"""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF_DIR = os.path.join(ROOT, "pdf")

STEPS = [
    ["build_manual.py", PDF_DIR, "rgb"],
    ["build_manual.py", PDF_DIR, "cmyk"],
    ["build_card.py", PDF_DIR, "rgb"],
    ["build_card.py", PDF_DIR, "cmyk"],
    ["build_docx.py"],
    ["preflight.py"],
]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(PDF_DIR, exist_ok=True)
    for step in STEPS:
        print("$ python", " ".join(step))
        subprocess.run([sys.executable] + step, cwd=here, check=True)


if __name__ == "__main__":
    main()
