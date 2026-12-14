import sys
sys.path.insert(0, ".")
from app.embedder import Embedder
from app.retriever import HybridRetriever

r = HybridRetriever(Embedder())

for q in ["思科怎么把接口配成 Trunk", "OSPF 邻居起不来", "端口镜像怎么配"]:
    print("=" * 60, "\n", q)
    for i, h in enumerate(r.retrieve(q, 5), 1):
        m = h["meta"]
        print(f"  [{i}] {m['file']} p{m['page']} | {m['heading_path'][:40]}")
