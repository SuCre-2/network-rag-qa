"""PDF / HTML / Markdown / TXT → 统一的块序列"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import fitz


@dataclass
class Block:
    type: str          # heading / para / command
    text: str
    page: int = 0
    level: int = 0     # 只有 heading 用


def page_lines(page):
    """把一页拆成 (文本, 字号, 是否加粗) 的行"""
    out = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            spans = line.get("spans", [])
            if not spans:
                continue
            text = "".join(s["text"] for s in spans)
            if not text.strip():
                continue
            size = max(s["size"] for s in spans)
            bold = any("bold" in s["font"].lower() for s in spans)
            out.append((text, size, bold))
    return out


def detect_noise(pages, scan=3, ratio=0.6):
    """跨页重复出现在页首/页尾的行 = 页眉页脚"""
    counter = Counter()
    for lines in pages:
        top = {l[0].strip() for l in lines[:scan] if l[0].strip()}
        bottom = {l[0].strip() for l in lines[-scan:] if l[0].strip()}
        for s in top | bottom:
            counter[s] += 1
    return {s for s, c in counter.items() if c / max(len(pages), 1) >= ratio and len(s) <= 120}


def parse_pdf(path: Path) -> list[Block]:
    doc = fitz.open(str(path))
    raw = [page_lines(p) for p in doc]

    # 正文主字号：按字符数加权统计
    sizes = Counter()
    for lines in raw:
        for text, size, _ in lines:
            sizes[round(size, 1)] += len(text)
    body = sizes.most_common(1)[0][0] if sizes else 10.0

    noise = detect_noise(raw)
    blocks = []

    for page_no, lines in enumerate(raw, start=1):
        lines = [l for l in lines if l[0].strip() not in noise]
        if sum(len(l[0]) for l in lines) < 40:      # 空白页/封面
            continue

        buf = []       # 累积正文
        for text, size, bold in lines:
            t = text.strip()
            if not t:
                continue

            is_heading = size >= body * 1.12 and len(t) <= 90
            if is_heading:
                if buf:
                    blocks.append(Block("para", "\n".join(buf), page_no))
                    buf = []
                level = 1 if size >= body * 1.45 else (2 if size >= body * 1.25 else 3)
                blocks.append(Block("heading", t, page_no, level))
            else:
                buf.append(t)
        if buf:
            blocks.append(Block("para", "\n".join(buf), page_no))

    return blocks
