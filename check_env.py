import torch, fitz, jieba, numpy
from sentence_transformers import SentenceTransformer

print("torch", torch.__version__, "cuda", torch.cuda.is_available())
print("pymupdf", fitz.__doc__.split("\n")[0])
print("numpy", numpy.__version__)

m = SentenceTransformer("models/bge-m3", device="cuda" if torch.cuda.is_available() else "cpu")
v = m.encode(["测试一句话"], normalize_embeddings=True)
print("向量维度", v.shape)
