# -*- coding: utf-8 -*-
"""Inline all local image assets into a single self-contained HTML file."""
import base64
import os
import re
import struct
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "index.html")
DST = os.path.join(BASE, "MindScale首页-2026-单文件版.html")

IMAGES = [
    "assets/hero-bg.png",
    "assets/mindmemos-hero.png",
    "assets/llm4ad-next-home-clean.png",
    "assets/mindskillos-coming-soon.png",
    "assets/frontier-science.png",
    "assets/frontier-timeseries.png",
    "assets/frontier-eda.png",
    "assets/frontier-decision.png",
]


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    w, h = struct.unpack(">II", head[16:24])
    return w, h


def main():
    with open(SRC, "r", encoding="utf-8") as f:
        html = f.read()

    total_b64 = 0
    for rel in IMAGES:
        path = os.path.join(BASE, rel)
        if not os.path.exists(path):
            print("MISSING:", rel)
            sys.exit(1)
        with open(path, "rb") as f:
            raw = f.read()
        b64 = base64.b64encode(raw).decode("ascii")
        total_b64 += len(b64)
        uri = "data:image/png;base64," + b64
        w, h = png_size(path)
        count = html.count(rel)
        html = html.replace(rel, uri)
        print("inlined %-38s %7.1f KB  %dx%d  refs=%d" % (rel, len(raw) / 1024.0, w, h, count))

    with open(DST, "w", encoding="utf-8") as f:
        f.write(html)

    size = os.path.getsize(DST)
    print("-" * 60)
    print("output:", DST)
    print("size:   %.2f MB (b64 payload %.2f MB)" % (size / 1048576.0, total_b64 / 1048576.0))

    leftover = re.findall(r"assets/[A-Za-z0-9_.-]+", html)
    print("leftover asset refs:", leftover if leftover else "none")


if __name__ == "__main__":
    main()
