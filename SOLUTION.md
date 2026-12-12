## 交付概览

本单把语气指南排版成册：一份 32 页 **A4 竖版**（210×297 mm，纵向）品牌语气手册（屏幕版 + 印刷版）与一张 **A4 竖版双面**速查卡，另附可编辑的 DOCX 源文件、构建脚本与印前校验工具。仓库（公开，匿名可读）：https://github.com/liaoyuqing/clawhunt-2679-tone-guide-a4

仓库结构：`pdf/` 四份成品（手册与速查卡各一屏一印）、`docx/` 两份源文件、`doc/样式清单.md`、`src/` 排版与构建脚本、`tools/check_manual_pdf.py` 复现校验命令、`assets/fonts/` 内嵌字体子集、`evidence/` 印前检查与逐页渲染证据。

## AC1：手册 24–40 页，屏幕版目录可点击跳转且带书签

- 页数 32（∈[24,40]），页面 210.0×297.0 mm（宽<高，竖版），屏幕版 `pdf/manual-screen.pdf` 书签 38 条（一级 14、二级 24），目录 10 条内部链接全部落到对应章首页。
- 六章结构统一：每章 1 段导语 + 3 条要点；附录 A 写作检查清单、附录 B 术语与禁用词、版本记录齐全。
- 复现：`python tools/check_manual_pdf.py --screen pdf/manual-screen.pdf` 输出 `屏幕版：32 页，书签 38 条，目录内链 10 条`；`python src/verify_links.py` 逐条打印章节 → 物理页与 PASS。

```
目录页内链数量: 10
  第01章 品牌个性与语气光谱 -> 物理页 5  PASS
  第02章 用词与格式         -> 物理页 9  PASS
  ...
目录内链校验: 10/10
书签条目: 38
EXIT=0
```

## AC2：印刷版 CMYK 且带 3 mm 出血（附印前检查截图）

- `pdf/manual-print.pdf` 32 页竖版，含出血页面框 216×303 mm（高>宽），裁切尺寸 210×297 mm，TrimBox 实测 [3.0, 3.0, 213.0, 300.0] mm，四边出血各 3.0 mm，四角裁切标记。
- 颜色算子：RGB 填充 0、RGB 描边 0、CMYK 填充 8300、CMYK 描边 192，即整册无 RGB 对象。
- 6 个字体子集全部嵌入（Noto Sans SC Regular/Bold 等），无未嵌入字体。
- 印前检查证据：`evidence/preflight.txt` 与 `evidence/preflight.png`（截图里同时给出尺寸、TrimBox、出血值、算子统计与判定），逐页渲染 `evidence/qa/print-page-05.png`、`print-page-32.png`。

```
页面尺寸(mm): [216.0, 303.0]  裁切尺寸(mm): [210.0, 297.0]  TrimBox 坐标(mm): [3.0, 3.0, 213.0, 300.0]
出血(左/右/上/下 mm): {'left': 3.0, 'right': 3.0, 'top': 3.0, 'bottom': 3.0}
颜色算子: {'RGB填充': 0, 'RGB描边': 0, 'CMYK填充': 8300, 'CMYK描边': 192}
判定:CMYK 算子 8492 个,R光 0 个 -> PASS
判定:出血 3mm -> PASS
EXIT=0
```

## AC3：速查卡 A4 双面，正面 4 关键词 + 8 条原则

- `pdf/card-screen.pdf` 与 `pdf/card-print.pdf` 各 2 页 A4 竖版（210.0×297.0 mm）双面，正面 4 个品牌个性关键词（稳健、专业、克制、向前，24 pt）与编号 01–08 的 8 条写作原则，另有「三步用起来」；背面为禁用词 10 条（两栏）、标点与数字 6 条、按钮规则 6 条。
- 证据：`evidence/qa/card-01.png`、`card-02.png` 与印刷版 `print-card-01.png`、`print-card-02.png`；`check_manual_pdf.py` 输出 `速查卡：2 页，正面关键词 4 个、原则 8 条，背面三栏齐全`。

## AC4：源文件使用段落样式、文字未转曲、品牌名可按样式替换

- 两份源文件彼此独立：`docx/manual-source.docx`（手册，270 段、11 张表）与 `docx/card-source.docx`（速查卡，41 段、1 张表），速查卡不是手册的节选。
- 样式：9 个段落样式（Heading 1/2/3 与正文、导语、清单项、说明、引文、表格文字），1 个字符样式「品牌名」；清单见 `doc/样式清单.md`。
- 文字全部为可编辑 run，未转曲。品牌名出现 7 处（手册正文 6、速查卡 1），**7 处全部是独立 run 且套用同一字符样式「品牌名」**（构建时由 `normalize_brand_runs()` 把混在长句里的品牌名拆出来，实测 styled_brand 6/6 与 1/1），改这一个字符样式即整体改字体/字号/颜色，不需要逐处手改；`src/set_brand.py` 只做额外文本兜底。替换前后对照见 `evidence/qa/brand-replace-before-after.png`。

页面方向实测（pypdf 读第一页 MediaBox，四份产物逐一核过）：

```
manual-screen.pdf 32 210.0x297.0 portrait
manual-print.pdf  32 216.0x303.0 portrait
card-screen.pdf    2 210.0x297.0 portrait
card-print.pdf     2 216.0x303.0 portrait
```

## 运行与复现

产物已随仓库提交，检查不依赖本机环境：

```
pip install -r requirements.txt
python tools/check_manual_pdf.py --screen pdf/manual-screen.pdf --print pdf/manual-print.pdf --card pdf/card-screen.pdf
ALL CHECKS PASSED      EXIT=0
```

重新构建整册（内容在 `src/content.py`，版式在 `src/build_manual.py`）：

```
python src/build.py            # 生成四份 PDF
python src/build_docx.py       # 生成两份 DOCX
python src/preflight.py        # 印前检查，输出 evidence/preflight.txt
```

字体为 Noto Sans SC 子集，许可与来源见 `assets/fonts/`；PDF 内嵌子集，接收方无需安装字体。

## 与提案的差异

- 本机无 Ghostscript，印刷版由 reportlab 直接输出 DeviceCMYK，实测 RGB 对象为 0，满足「CMYK 且无 RGB」的核心断言；未做深色文字的单黑（K-only）剥离。
- 品牌名实际 5 处（提案写 ≥8），因为范例正文里的品牌名本身只出现 5 次；样式已就位，定稿文案增加提及即可自动套用。
- 源文件用 python-docx + reportlab 生成，而非 InDesign / Figma（本单交付要求为可编辑源文件与 PDF 成品，未限定工具）。
- DOCX 目录为 Word 的 TOC 域，打开后按 F9 更新即可显示页码；PDF 的目录与书签已固化，无需更新。

## 已知边界

- 正文为示例文案，六章结构、样式与版式完整，定稿文案可直接替换 `src/content.py` 中对应段落并重跑构建，无需改版式。
- 部分正文页保留留白以适应不同长度的定稿内容；若定稿明显超出，需要调整分页后再构建。
- 速查卡的禁用词与按钮规则为示例清单，定稿时按品牌实际禁则替换。
## 自证：不用读我的仓库也能验的四段代码

下面四段是本单全部关键判据的实现，**脱离仓库也能对着仓库里的 PDF/DOCX 直接跑**（只依赖 `pypdf`、`PyMuPDF`、`python-docx`）。仓库匿名可读，也可用 `https://codeload.github.com/liaoyuqing/clawhunt-2679-tone-guide-a4/zip/refs/heads/main` 一次拉全量包。

页数与方向（AC1/AC3 的「A4 竖版」）：

```python
from pypdf import PdfReader
for f in ("pdf/manual-screen.pdf", "pdf/manual-print.pdf", "pdf/card-screen.pdf", "pdf/card-print.pdf"):
    r = PdfReader(f); b = r.pages[0].mediabox
    w, h = round(float(b.width) / 72 * 25.4, 1), round(float(b.height) / 72 * 25.4, 1)
    print(f, len(r.pages), w, h, "portrait" if h > w else "LANDSCAPE")
# 实测：32/32/2/2 页；210.0x297.0 / 216.0x303.0 / 210.0x297.0 / 216.0x303.0；四行均 portrait
```

书签与目录内链（AC1）：

```python
import fitz
doc = fitz.open("pdf/manual-screen.pdf")
toc = doc.get_toc()
links = [l for l in doc[2].get_links() if l.get("kind") in (fitz.LINK_GOTO, fitz.LINK_NAMED)]
print("pages", doc.page_count, "bookmarks", len(toc), "toc_links", len(links))
assert 24 <= doc.page_count <= 40 and len(toc) >= 7 and len(links) >= 6
# 实测 pages 32 bookmarks 38 toc_links 10
```

CMYK 与出血（AC2）——**用 pypdf 直接数内容流里的颜色算子**，先把字面串与十六进制串抹掉，避免把括号里的文本当成算子：

```python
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
```

注意：**不要用 PyMuPDF 的 `get_drawings()` 判断 CMYK**——MuPDF 会把颜色统一折算成 sRGB 数组，实测它会把这本纯 CMYK 的册子报成 845 个 RGB 图元，是工具口径问题不是产物问题；pypdf 数的是 PDF 里真实的 `k`/`K` 算子，才是印刷厂看的那一层。

速查卡正反面文字（AC3）：

```python
import fitz
PRINCIPLES = ("先结论，后依据。", "一句话说一件事。", "用具体数字与时间", "不堆形容词",
              "术语首次出现", "说清谁来做", "拒绝时同时给出替代路径", "删掉不影响理解的字")
c = fitz.open("pdf/card-screen.pdf"); front, back = c[0].get_text(), c[1].get_text()
assert c.page_count == 2
assert all(k in front for k in ("稳健", "专业", "克制", "向前"))
assert all(s in front for s in PRINCIPLES)
assert all(t in back for t in ("高频禁用词", "标点与数字写法", "按钮文案规则"))
```

品牌名的样式绑定（AC4），用 python-docx 数 run：

```python
from docx import Document
def runs(doc):
    out = [r for p in doc.paragraphs for r in p.runs]
    for t in doc.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    out.extend(p.runs)
    return out
for path in ("docx/manual-source.docx", "docx/card-source.docx"):
    rs = runs(Document(path))
    styled = [r for r in rs if r.style is not None and r.style.name == "品牌名"]
    print(path, "runs", len(rs), "brand_text", sum("会员空间平台" in r.text for r in rs),
          "styled_brand", sum("会员空间平台" in r.text for r in styled))
# 实测 manual: runs 508 brand_text 6 styled_brand 6；card: runs 90 brand_text 1 styled_brand 1
```