from pathlib import Path

ROOT = Path(__file__).parent          # 项目根目录,不管从哪启动都指向这里

# ---- 路径 ----
UPLOAD_DIR = ROOT / "uploads"         # 上传的原始文件
CHROMA_DIR = ROOT / "chroma_db"       # 向量库持久化目录
CORPUS_JSONL = ROOT / "out" / "corpus.jsonl"   # 切块结果(便于断点续传和排查)

# ---- 切块参数(开题定稿,别随便改) ----
CHUNK_SIZE    = 600     # 正文块上限(字符)
CHUNK_OVERLAP = 120     # 相邻块重叠
CMD_HARD_MAX  = 1200    # 命令块硬上限,超了二次切

# ---- 检索参数 ----
TOP_K_EACH = 20         # BM25 与向量各取多少条
RRF_K      = 60         # RRF 的平滑常数
TOP_N      = 5          # 融合后留几条当上下文

# ---- 模型 ----
EMB_MODEL  = "BAAI/bge-m3"
EMB_DIM    = 1024       # 启动时要断言,防模型加载错
COLLECTION = "net_docs"

# ---- 生成 ----
TEMPERATURE = 0.2
DEEPSEEK_MODEL = "deepseek-chat"

# ---- 清理 ----
MIN_CHARS = 20          # 小于这个长度的碎片不参与检索

for d in (UPLOAD_DIR, CHROMA_DIR, CORPUS_JSONL.parent):
    d.mkdir(parents=True, exist_ok=True)