import fitz
PRINCIPLES = ("先结论，后依据。", "一句话说一件事。", "用具体数字与时间", "不堆形容词",
              "术语首次出现", "说清谁来做", "拒绝时同时给出替代路径", "删掉不影响理解的字")
c = fitz.open("pdf/card-screen.pdf"); front, back = c[0].get_text(), c[1].get_text()
assert c.page_count == 2
assert all(k in front for k in ("稳健", "专业", "克制", "向前"))
assert all(s in front for s in PRINCIPLES)          # 8 条原则
assert all(t in back for t in ("高频禁用词", "标点与数字写法", "按钮文案规则"))
