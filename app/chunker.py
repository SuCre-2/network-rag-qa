"""标题感知 + 命令感知的分块"""
from __future__ import annotations

import re
from dataclasses import dataclass

from app.parsers import Block

CMD_PATTERNS = [
    r"^\s*[A-Za-z][\w\-]{0,30}\((?:config|cfg)[\w\-]*\)[#>]\s?\S",
    r"^\s*(Router|Switch|Device|R\d)[\w\-\.]*[#>]\s?\S",
    r"^\s*[\[<]\s*(Huawei|H3C|Switch|Device)\S*[\]>]",
]


def is_cmd(line: str) -> bool:
    return any(re.match(p, line, re.I) for p in CMD_PATTERNS)


def looks_like_wrap(line: str) -> bool:
    """PDF 表格里被换行的命令续行"""
    t = line.strip()
    return (0 < len(t) <= 40 and t[0].islower()
            and "," not in t and len(t.split()) <= 3
            and not t.endswith((".", ":")))


@dataclass
class Chunk:
    text: str
    heading_path: str
    page: int
    kind: str          # text / command


def split_text(text: str, max_chars=800, overlap=120):
    if len(text) <= max_chars:
        return [text]
    sents = re.split(r"(?<=[。！？；.!?;])", text)
    out, cur = [], ""
    for s in sents:
        if len(cur) + len(s) <= max_chars:
            cur += s
        else:
            if cur:
                out.append(cur)
            cur = cur[-overlap:] + s if cur else s
    if cur:
        out.append(cur)
    return out


def chunk_blocks(blocks: list[Block], max_chars=800, overlap=120, hard_max=1600):
    stack = []          # [(level, 标题)]
    chunks: list[Chunk] = []
    buf: list[str] = []
    buf_page = 0

    def path():
        return " > ".join(t for _, t in stack)

    def flush():
        nonlocal buf
        if not buf:
            return
        text = "\n".join(buf).strip()
        buf = []
        for piece in split_text(text, max_chars, overlap):
            chunks.append(Chunk(piece, path(), buf_page, "text"))

    for b in blocks:
        if b.type == "heading":
            flush()
            while stack and stack[-1][0] >= b.level:
                stack.pop()
            stack.append((b.level, b.text))
            continue

        # 命令块：收集连续命令行（含续行）
        if is_cmd(b.text.splitlines()[0]) or is_cmd(b.text):
            flush()
            lines = []
            for line in b.text.splitlines():
                if lines and looks_like_wrap(line):
                    lines[-1] += " " + line.strip()      # 拼回上一行
                else:
                    lines.append(line.rstrip())
            merged = "\n".join(lines)
            # 超硬上限就按命令行边界切
            if len(merged) <= hard_max:
                chunks.append(Chunk(merged, path(), b.page, "command"))
            else:
                cur = []
                for line in lines:
                    if cur and is_cmd(line) and sum(len(x) for x in cur) > hard_max * 0.5:
                        chunks.append(Chunk("\n".join(cur), path(), b.page, "command"))
                        cur = []
                    cur.append(line)
                if cur:
                    chunks.append(Chunk("\n".join(cur), path(), b.page, "command"))
            continue

        if not buf:
            buf_page = b.page
        buf.append(b.text)

    flush()
    return chunks
