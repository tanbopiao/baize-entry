"""白泽 · 追问留痕算子。

连续追问时记住已核验的事实：
- 相似问题直接沿用已核验结论，不重复检索（省额度、快）；
- 留痕记录「沿用」标记，不把旧答案伪装成新检索结果。

边界：只按文本相似度复用，不做事实时效性判断；
带时间敏感词的问题（如"最新""现在"）建议使用方绕过留痕强制重查。
"""
from typing import Dict, Optional

from .models import Answer
from .textops import jaccard

_DEFAULT_THRESHOLD = 0.60

# 时间敏感标记：命中则跳过留痕复用，强制重新检索
_TIME_SENSITIVE_MARKERS = ("最新", "现在", "今天", "目前", "当前", "实时")


class FollowupMemory:
    """已核验事实留痕：问题 → 答案。"""

    def __init__(self, threshold: float = _DEFAULT_THRESHOLD):
        self.threshold = threshold
        self.verified: Dict[str, Answer] = {}

    def lookup(self, question: str) -> Optional[Answer]:
        if any(m in question for m in _TIME_SENSITIVE_MARKERS):
            return None
        for q, ans in self.verified.items():
            if jaccard(question, q) >= self.threshold:
                return ans
        return None

    def remember(self, question: str, answer: Answer) -> None:
        self.verified[question] = answer

    def __len__(self) -> int:
        return len(self.verified)
