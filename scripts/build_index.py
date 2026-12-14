"""扫描语料目录 → 解析 → 分块 → 编码 → 存盘"""
import sys
sys.path.insert(0, ".")

import os
from pathlib import Path

import numpy as np

from app.embedder import Embedder
from app.parsers import parse_pdf
from app.chunker import chunk_blocks

CORPUS = Path("corpus")
OUT = Path("data/index/index.npz")


def collect_files():
    exts = {".pdf"}
    return [p for p in CORPUS.rglob("*") if p.suffix.lower() in exts]


def main():
    files = collect_files()
    print("文件数", len(files))

    all_ids, all_texts, all_metas = [], [], []

    for i, fp in enumerate(files, 1):
        blocks = parse_pdf(fp)
        chunks = chunk_blocks(blocks)
        for n, c in enumerate(chunks):
            all_ids.append(f"{fp.stem}-{n}")
            all_texts.append(c.text)
            all_metas.append({
                "source": str(fp),
                "file": fp.name,
                "page": c.page,
                "heading_path": c.heading_path,
                "kind": c.kind,
            })
        print(f"[{i}/{len(files)}] {fp.name} → {len(chunks)} 块")

    print("总块数", len(all_texts))

    embedder = Embedder()
    print("编码中……")
    mat = embedder.encode_docs(all_texts).astype("float32")
    print("矩阵形状", mat.shape)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".npz.tmp")
    with open(tmp, "wb") as f:
        np.savez(f,
                 ids=np.array(all_ids, dtype=object),
                 texts=np.array(all_texts, dtype=object),
                 metas=np.array(all_metas, dtype=object),
                 mat=mat)
    os.replace(tmp, OUT)          # 原子替换
    print("已写入", OUT, f"{OUT.stat().st_size/1048576:.0f} MB")


if __name__ == "__main__":
    main()
