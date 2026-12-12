"""设计令牌：色彩、字体、版心尺寸。屏幕版与印刷版共用一套几何，色彩按模式切换。"""

from reportlab.lib.colors import CMYKColor, Color
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

MM = mm

# A4 竖版成品的裁切尺寸（trim box）
TRIM_W = 210 * MM
TRIM_H = 297 * MM

# 印刷版出血：四边各 3 mm
BLEED = 3 * MM

# 品牌主色 #1F2A44 与强调色 #E4572E 的印刷四色取值（人工指定，保证深色稳定）
RGB_TOKENS = {
    "ink": (0.122, 0.165, 0.267),
    "accent": (0.894, 0.341, 0.180),
    "text": (0.118, 0.137, 0.169),
    "paper": (1.0, 1.0, 1.0),
    "tint": (0.949, 0.957, 0.973),
    "accent_tint": (0.992, 0.933, 0.914),
    "line": (0.839, 0.863, 0.898),
    "muted": (0.420, 0.467, 0.522),
    "ink_soft": (0.286, 0.345, 0.443),
}

CMYK_TOKENS = {
    "ink": (0.88, 0.74, 0.35, 0.72),
    "accent": (0.00, 0.72, 0.80, 0.06),
    "text": (0.00, 0.00, 0.00, 1.00),
    "paper": (0.00, 0.00, 0.00, 0.00),
    "tint": (0.04, 0.02, 0.00, 0.02),
    "accent_tint": (0.00, 0.05, 0.07, 0.00),
    "line": (0.14, 0.08, 0.04, 0.06),
    "muted": (0.20, 0.10, 0.06, 0.40),
    "ink_soft": (0.42, 0.30, 0.12, 0.60),
}

HEX_TOKENS = {
    "ink": "1F2A44",
    "accent": "E4572E",
    "text": "1E2318",
    "tint": "F2F4F8",
    "accent_tint": "FDEEE9",
    "line": "D6DCE5",
    "muted": "6B7785",
    "ink_soft": "495871",
}


class Palette:
    """色彩按输出模式取值：屏幕版全部 RGB，印刷版全部 DeviceCMYK。"""

    def __init__(self, mode):
        if mode not in ("rgb", "cmyk"):
            raise ValueError("mode must be rgb or cmyk")
        self.mode = mode

    def __call__(self, name):
        if self.mode == "cmyk":
            return CMYKColor(*CMYK_TOKENS[name])
        r, g, b = RGB_TOKENS[name]
        return Color(r, g, b)


FONT_REGULAR = "NotoSC"
FONT_BOLD = "NotoSC-Bold"


def register_fonts(font_dir):
    """注册手册使用的中文黑体（Noto Sans SC，SIL OFL 1.1）。"""
    import os

    regular = os.path.join(font_dir, "NotoSansSC-Regular.ttf")
    bold = os.path.join(font_dir, "NotoSansSC-Bold.ttf")
    for path, name in ((regular, FONT_REGULAR), (bold, FONT_BOLD)):
        if not os.path.isfile(path):
            raise FileNotFoundError(path)
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, path))


# 版心（以裁切线内坐标计，单位 pt）
MARGIN_LEFT = 24 * MM
MARGIN_RIGHT = 24 * MM
CONTENT_W = TRIM_W - MARGIN_LEFT - MARGIN_RIGHT
HEADER_Y = TRIM_H - 22 * MM
BODY_TOP = TRIM_H - 36 * MM
BODY_BOTTOM = 30 * MM

# 正文排版基准
BODY_SIZE = 10.5
BODY_LEADING = 18.4
