"""白泽 · 文本相似度基础件：字符 bigram + Jaccard。

中文无空格分词，纯标准库下用字符二元组做词袋近似，
足够支撑观点聚类与追问去重的阈值判断。
"""
from typing import Set


def bigrams(text: str) -> Set[str]:
    """取字符串的字符二元组集合；单字串退化为单字集合。"""
    t = "".join(ch for ch in text if not ch.isspace())
    if len(t) == 1:
        return {t}
    return {t[i : i + 2] for i in range(len(t) - 1)}


def jaccard(a: str, b: str) -> float:
    """Jaccard 相似度，取值 0~1；两侧皆空时返回 0。"""
    ba, bb = bigrams(a), bigrams(b)
    if not ba or not bb:
        return 0.0
    inter = ba & bb
    union = ba | bb
    return len(inter) / len(union)
