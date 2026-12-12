import fitz
doc = fitz.open("pdf/manual-screen.pdf")
toc = doc.get_toc()
links = [l for l in doc[2].get_links() if l.get("kind") in (fitz.LINK_GOTO, fitz.LINK_NAMED)]
print("pages", doc.page_count, "bookmarks", len(toc), "toc_links", len(links))
assert 24 <= doc.page_count <= 40 and len(toc) >= 7 and len(links) >= 6
# 实测 pages 32 bookmarks 38 toc_links 10
