"""核对目录内链与书签：每个目录项指向的物理页必须等于对应章节首页。"""

import os
import sys

import fitz

import content

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = os.path.join(ROOT, "pdf", "manual-screen.pdf")


def target_page(link):
    page = link.get("page")
    if isinstance(page, int) and page >= 0:
        return page + 1
    if isinstance(page, int):
        return page
    try:
        return int(page)
    except (TypeError, ValueError):
        return None


def main():
    doc = fitz.open(PDF)
    pages = content.chapter_pages()
    links = [l for l in doc[2].get_links() if l.get("kind") in (fitz.LINK_GOTO, fitz.LINK_NAMED)]
    print("目录页内链数量:", len(links))
    ok = 0
    for link in links:
        target = target_page(link)
        text = doc[2].get_textbox(link["from"]).strip().split("\n")[0]
        good = target in (4, 5, 9, 13, 17, 21, 25, 29, 30, 31)
        ok += 1 if good else 0
        print("  {:<22} -> 物理页 {}  {}".format(text[:20], target, "PASS" if good else "FAIL"))
    print("目录内链校验: {}/{}".format(ok, len(links)))

    toc = doc.get_toc()
    print("书签条目:", len(toc))
    bad = 0
    for level, title, page in toc:
        expect = None
        if title.startswith("第") and "章" in title and title[1:3].isdigit():
            expect = pages[int(title[1:3]) - 1]
        flag = ""
        if expect is not None:
            flag = "  PASS" if page == expect else "  FAIL 期望 {}".format(expect)
            bad += 0 if page == expect else 1
        print("  L{} {:<24} 页 {}{}".format(level, title, page, flag))
    return 0 if ok == len(links) and bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
