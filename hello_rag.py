import os
from pathlib import Path

import fitz
import numpy as np
from openai import OpenAI
from sentence_transformers import SentenceTransformer

# ---------- 0. 读 key ----------
for line in Path(".env").read_text(encoding="utf-8").splitlines():
    if line.startswith("DEEPSEEK_API_KEY="):
        os.environ["DEEPSEEK_API_KEY"] = line.split("=", 1)[1].strip()

# ---------- 1. 抽文字 ----------
doc = fitz.open("corpus/sample.pdf")
text = "\n".join(page.get_text() for page in doc)
print("总字符数", len(text))

# ---------- 2. 粗暴切块 ----------
chunks = [text[i:i + 500] for i in range(0, len(text), 500)]
print("块数", len(chunks))

# ---------- 3. 向量化 ----------
model = SentenceTransformer("models/bge-m3", device="cuda")
vectors = model.encode(chunks, batch_size=32, normalize_embeddings=True)

# ---------- 4. 检索 ----------
question = "怎么配置 Trunk"
qvec = model.encode([question], normalize_embeddings=True)[0]
scores = vectors @ qvec
top = np.argsort(-scores)[:3]
context = "\n\n".join(chunks[i] for i in top)

# ---------- 5. 生成 ----------
client = OpenAI(api_key=os.environ["DEEPSEEK_API_KEY"],
                base_url="https://api.deepseek.com")
resp = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "system", "content": "只依据资料回答；资料不足就说没有，不要编。"},
        {"role": "user", "content": f"资料：\n{context}\n\n问题：{question}"},
    ],
    temperature=0.2,
)
print(resp.choices[0].message.content)
