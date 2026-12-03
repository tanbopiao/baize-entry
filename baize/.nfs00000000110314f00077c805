"""白泽 · 观点聚类算子。

把多路检索取回的证据按「结论相似度」聚成观点组：
同一结论的不同来源归为一组，不同结论各自成组。

边界：只按文本相似度聚类，不预设立场、不合并措辞——
聚类结果保留各组原话，不做悄悄折中。
"""
from typing import Dict, List

from .models import Evidence
from .textops import jaccard

_DEFAULT_THRESHOLD = 0.35


def cluster_evidences(evidences: List[Evidence], threshold: float = _DEFAULT_THRESHOLD) -> List[Dict]:
    """贪心聚类：按证据顺序与已有组比较，相似即并入，否则新开一组。

    返回 [{"claim_text": str, "evidences": List[Evidence]}]，保持首次出现顺序。
    """
    clusters: List[Dict] = []
    for ev in evidences:
        placed = False
        for c in clusters:
            if jaccard(ev.claim_text, c["claim_text"]) >= threshold:
                c["evidences"].append(ev)
                placed = True
                break
        if not placed:
            clusters.append({"claim_text": ev.claim_text, "evidences": [ev]})
    return clusters
