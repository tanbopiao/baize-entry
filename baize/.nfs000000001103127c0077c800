"""白泽 · 问题解析算子。

输入：用户原始问题。
输出：问题画像（子问题列表、是否争议型问题）。

边界：只做结构与意图的保守拆分，不做实体链接、不改写语义；
拆不开就整句作为一个子问题，宁缺毋滥。
"""
from typing import Dict, List

# 争议型问题的常见标记：出现即认为该问题可能存在真实分歧
_CONTEST_MARKERS = (
    "吗", "呢", "是否", "能不能", "该不该", "会不会",
    "有没有", "哪个", "哪些", "谁", "还是", "到底",
)

# 保守拆分用的并列连接词：仅在拆出的两段都足够长时才采用
_SEPARATORS = ("以及", "和", "与", "还是")

_MIN_SUB_LEN = 4


def parse_question(question: str) -> Dict:
    """解析问题，返回 {question, sub_questions, contested}。"""
    q = question.strip().strip("？?。 ")
    if not q:
        raise ValueError("问题不能为空")

    contested = any(m in q for m in _CONTEST_MARKERS)
    sub_questions: List[str] = [q]

    for sep in _SEPARATORS:
        parts = [p.strip("？?。 ，, ") for p in q.split(sep)]
        parts = [p for p in parts if len(p) >= _MIN_SUB_LEN]
        if len(parts) > 1:
            sub_questions = parts
            break

    return {"question": q, "sub_questions": sub_questions, "contested": contested}
