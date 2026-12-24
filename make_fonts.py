# -*- coding: utf-8 -*-
"""把页面字体嵌入 index.html（改过页面文字后运行一次）。

为什么需要：中文标题字体 MS Display（基于得意黑 Smiley Sans，SIL OFL 1.1）只嵌入了页面上
实际用到的字，体积约 100 KB，不依赖任何外部字体服务。改了 index.html 里的文字后，
新出现的字需要重新生成一次子集，否则这些字会退回系统字体。

用法：
    pip install fonttools brotli
    python3 make_fonts.py          # 更新 index.html 里 @fonts:start ~ @fonts:end 之间的内容
    python3 make_standalone.py     # 再按原流程生成单文件版

字体来源与许可见 assets/fonts/OFL-SmileySans.txt、assets/fonts/OFL-Michroma.txt。
"""
import base64
import html
import io
import os
import re
import sys

from fontTools import subset
from fontTools.ttLib import TTFont

BASE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(BASE, "index.html")
DISPLAY_SRC = os.path.join(BASE, "assets", "fonts", "MSDisplay-source.ttf")
HUD_WOFF2 = os.path.join(BASE, "assets", "fonts", "michroma-latin-400.woff2")

START = "/* @fonts:start"
END = "/* @fonts:end */"

# 常用标点与符号：即使页面暂时没用到，也一并保留
EXTRA = "".join(chr(c) for c in range(0x20, 0x7F)) + "，。、；：？！“”‘’（）【】《》—…·「」『』～％＋－×→←↑↓↗"


def page_characters(source):
    body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", source, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", " ", body))
    return sorted(set(ch for ch in text + EXTRA if ord(ch) >= 0x20))


def display_subset(chars):
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["*"]
    options.name_IDs = ["*"]
    options.notdef_outline = True
    font = TTFont(DISPLAY_SRC)
    subsetter = subset.Subsetter(options)
    subsetter.populate(text="".join(chars))
    subsetter.subset(font)
    font.flavor = "woff2"
    buffer = io.BytesIO()
    font.save(buffer)
    return buffer.getvalue(), len(font.getBestCmap())


def main():
    with open(INDEX, "r", encoding="utf-8") as f:
        source = f.read()
    if START not in source or END not in source:
        print("index.html 里没有找到 @fonts:start / @fonts:end 标记")
        sys.exit(1)

    chars = page_characters(source)
    display_bytes, glyphs = display_subset(chars)
    with open(HUD_WOFF2, "rb") as f:
        hud_bytes = f.read()

    block = (
        START + " — 由 make_fonts.py 生成，请勿手改 */\n"
        '    @font-face {\n'
        '      font-family: "MS Display";\n'
        '      src: url(data:font/woff2;base64,' + base64.b64encode(display_bytes).decode("ascii") + ') format("woff2");\n'
        '      font-display: swap;\n'
        '    }\n'
        '    @font-face {\n'
        '      font-family: "Michroma";\n'
        '      src: url(data:font/woff2;base64,' + base64.b64encode(hud_bytes).decode("ascii") + ') format("woff2");\n'
        '      font-display: swap;\n'
        '      size-adjust: 90%;\n'
        '      unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+2000-206F, U+2074, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;\n'
        '    }\n'
        "    " + END
    )
    head, rest = source.split(START, 1)
    _, tail = rest.split(END, 1)
    with open(INDEX, "w", encoding="utf-8") as f:
        f.write(head + block + tail)

    print("MS Display: %d 字, %.1f KB" % (glyphs, len(display_bytes) / 1024.0))
    print("Michroma:   %.1f KB" % (len(hud_bytes) / 1024.0))
    print("已更新", INDEX)


if __name__ == "__main__":
    main()
