"""DeepSeek 流式生成"""
import os
from pathlib import Path

from openai import OpenAI


class Generator:
    def __init__(self, model="deepseek-chat", temperature=0.2, max_tokens=1200):
        self.client = OpenAI(api_key=os.environ["DEEPSEEK_API_KEY"],
                             base_url="https://api.deepseek.com")
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.system = Path("app/prompts/system_rag.txt").read_text(encoding="utf-8")

    def build_context(self, hits, max_chars=6000):
        parts, used, total = [], [], 0
        for i, h in enumerate(hits, 1):
            m = h["meta"]
            head = f"[{i}] {m['file']}｜{m['heading_path']}｜第{m['page']}页"
            piece = f"{head}\n{h['text']}"
            if total + len(piece) > max_chars and used:
                break
            parts.append(piece)
            used.append(h)
            total += len(piece)
        return "\n\n".join(parts), used

    def stream(self, question, hits):
        context, used = self.build_context(hits)
        user = f"【参考资料】\n{context}\n\n【问题】{question}"
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": self.system},
                      {"role": "user", "content": user}],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            stream=True,
        )
        for chunk in resp:
            delta = chunk.choices[0].delta.content if chunk.choices else None
            if delta:
                yield delta
