"""BM25 + 向量 + RRF"""
import re

import numpy as np
from rank_bm25 import BM25Okapi

from app.textutil import tokenize
from app.query_rewrite import expand


class HybridRetriever:
    def __init__(self, embedder, index_path="data/index/index.npz",
                 rrf_k=60, final_k=5):
        data = np.load(index_path, allow_pickle=True)
        self.ids = list(data["ids"])
        self.texts = list(data["texts"])
        self.metas = list(data["metas"])
        self.mat = data["mat"]
        self.embedder = embedder
        self.rrf_k = rrf_k
        self.final_k = final_k

        # 预先分好词，避免每次查询都重算
        self.tokens = [tokenize(t) for t in self.texts]
        self.bm25 = BM25Okapi(self.tokens)

    def search_bm25(self, query, top_k=50):
        toks = tokenize(expand(query))
        scores = self.bm25.get_scores(toks)
        order = np.argsort(-scores)[:top_k]
        return [{"i": int(i), "score": float(scores[i])} for i in order]

    def search_vector(self, query, top_k=50):
        qv = self.embedder.encode_query(query)
        scores = self.mat @ qv
        order = np.argsort(-scores)[:top_k]
        return [{"i": int(i), "score": float(scores[i])} for i in order]

    def rrf(self, list_a, list_b, top_k=None):
        k = self.rrf_k
        total = {}
        for rank, item in enumerate(list_a, 1):
            total[item["i"]] = total.get(item["i"], 0) + 1 / (k + rank)
        for rank, item in enumerate(list_b, 1):
            total[item["i"]] = total.get(item["i"], 0) + 1 / (k + rank)
        ranked = sorted(total.items(), key=lambda x: -x[1])
        return ranked[: top_k or self.final_k]

    def retrieve(self, query, top_k=None, vendor=None):
        def keep(item):
            if not vendor or vendor == "all":
                return True
            return self.metas[item["i"]].get("vendor") == vendor

        a = [x for x in self.search_bm25(query) if keep(x)]
        b = [x for x in self.search_vector(query) if keep(x)]
        fused = self.rrf(a, b, top_k)
        return [{"text": self.texts[i], "meta": self.metas[i], "score": s}
                for i, s in fused]
