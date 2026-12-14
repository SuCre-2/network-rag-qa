import sys
sys.path.insert(0, ".")

import numpy as np
from app.embedder import Embedder

data = np.load("data/index/index.npz", allow_pickle=True)
ids, texts, metas, mat = data["ids"], data["texts"], data["metas"], data["mat"]

embedder = Embedder()
q = "思科交换机怎么配置 Trunk"
qv = embedder.encode_query(q)

scores = mat @ qv
top = np.argsort(-scores)[:5]

for rank, i in enumerate(top, 1):
    m = metas[i]
    print(f"[{rank}] {scores[i]:.3f} {m['file']} p{m['page']}")
    print("    ", texts[i][:80].replace("\n", " "))
