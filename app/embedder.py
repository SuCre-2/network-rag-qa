"""BGE-M3 编码器"""
from sentence_transformers import SentenceTransformer


class Embedder:
    def __init__(self, model_path="models/bge-m3", device=None):
        import torch
        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = SentenceTransformer(model_path, device=device)
        self.dim = self.model.get_sentence_embedding_dimension()
        self.device = device

    def encode_docs(self, texts, batch_size=32):
        vecs = self.model.encode(texts, batch_size=batch_size,
                                 normalize_embeddings=True,
                                 show_progress_bar=False)
        return vecs

    def encode_query(self, text):
        return self.model.encode([text], normalize_embeddings=True)[0]
