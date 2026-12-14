import sys
sys.path.insert(0, ".")
from pathlib import Path
import statistics
from app.parsers import parse_pdf
from app.chunker import chunk_blocks

blocks = parse_pdf(Path(sys.argv[1]))
chunks = chunk_blocks(blocks)
lens = [len(c.text) for c in chunks]
cmds = [c for c in chunks if c.kind == "command"]
print(f"块数 {len(chunks)}｜命令块 {len(cmds)}（{len(cmds)/len(chunks):.0%}）"
      f"｜平均 {statistics.mean(lens):.0f} 字｜最长 {max(lens)}")
print("标题路径示例：", chunks[len(chunks)//2].heading_path)
print("命令块示例：\n", cmds[0].text[:200] if cmds else "无")
