"""从 ModelScope 下载 BGE-M3（国内可访问）"""
import urllib.parse
import urllib.request
from pathlib import Path

FILES = [
    "config.json", "config_sentence_transformers.json", "modules.json",
    "sentence_bert_config.json", "tokenizer.json", "tokenizer_config.json",
    "special_tokens_map.json", "sentencepiece.bpe.model",
    "pytorch_model.bin", "1_Pooling/config.json",
]
API = "https://modelscope.cn/api/v1/models/BAAI/bge-m3/repo?Revision=master&FilePath="

for name in FILES:
    dest = Path("models/bge-m3") / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        print("跳过", name)
        continue
    url = API + urllib.parse.quote(name)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
        f.write(r.read())
    print("完成", name)
