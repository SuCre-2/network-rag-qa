"""中英混合分词：中文 jieba，英文词项 + 短语 n-gram"""
import re
import jieba

ASCII_WORD = re.compile(r"[A-Za-z][A-Za-z0-9_\-\.]*")
CJK = re.compile(r"[\u4e00-\u9fff]+")

STOP = {"的", "了", "和", "与", "在", "是", "有", "对", "the", "a", "an", "of", "to", "and"}


def tokenize(text: str, phrase_max: int = 4) -> list[str]:
    tokens = []

    # 1) 英文词项
    words = [w.lower() for w in ASCII_WORD.findall(text)]
    tokens += [w for w in words if len(w) >= 2 and w not in STOP]

    # 2) 英文短语（2..4 词），只在连续英文之间生成
    for run in split_runs(text):
        for n in range(2, min(phrase_max, len(run)) + 1):
            for i in range(len(run) - n + 1):
                tokens.append(" ".join(run[i:i + n]))

    # 3) 中文
    for seg in CJK.findall(text):
        tokens += [w for w in jieba.lcut(seg) if len(w) >= 2 and w not in STOP]

    return tokens


def split_runs(text: str):
    """把文本切成若干段连续的英文词"""
    runs, cur = [], []
    for m in re.finditer(r"[\u4e00-\u9fff]|" + ASCII_WORD.pattern, text):
        t = m.group(0)
        if CJK.match(t):
            if cur:
                runs.append(cur)
                cur = []
        else:
            cur.append(t.lower())
    if cur:
        runs.append(cur)
    return runs
