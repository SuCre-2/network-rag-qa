from fastapi import FastAPI

app = FastAPI(title="网络知识问答系统", version="0.1.0")


@app.get("/ping")
def ping():
    return {"ok": True}