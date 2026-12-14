"""FastAPI 服务"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.embedder import Embedder
from app.generator import Generator
from app.retriever import HybridRetriever

app = FastAPI(title="网络知识问答")
embedder = Embedder()
retriever = HybridRetriever(embedder)
generator = Generator()

WEB = Path(__file__).resolve().parent.parent / "web"


class AskRequest(BaseModel):
    question: str
    top_k: int = 5
    vendor: str | None = None
    use_rag: bool = True


@app.get("/api/stats")
def stats():
    return {"chunks": len(retriever.texts), "dim": embedder.dim, "device": embedder.device}


@app.post("/api/ask")
def ask(req: AskRequest):
    hits = retriever.retrieve(req.question, req.top_k, req.vendor) if req.use_rag else []

    def sse():
        for delta in generator.stream(req.question, hits):
            yield f"data: {json.dumps({'type': 'delta', 'text': delta}, ensure_ascii=False)}\n\n"
        sources = [{"index": i, "file": h["meta"]["file"], "page": h["meta"]["page"],
                    "heading_path": h["meta"]["heading_path"], "text": h["text"]}
                   for i, h in enumerate(hits, 1)]
        yield f"data: {json.dumps({'type': 'sources', 'sources': sources}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return StreamingResponse(sse(), media_type="text/event-stream")


@app.get("/")
def index():
    return FileResponse(WEB / "index.html")


app.mount("/static", StaticFiles(directory=str(WEB)), name="static")
