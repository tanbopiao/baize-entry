"""白泽 · 结论—证据对齐算子。

把聚类结果对齐为观点对象：每条观点挂接全部来源、发布时间、
原文摘录与适用条件。适用条件取组内第一条非空声明——
有条件的结论必须带着条件走，不许说成绝对正确。

边界：不做事实真伪判定，只做「谁在什么条件下说过什么」的结构化挂接。
"""
from typing import Dict, List

from .models import Evidence, Viewpoint


def align_clusters(clusters: List[Dict]) -> List[Viewpoint]:
    """聚类结果 → 观点列表（挂接证据与适用条件）。"""
    viewpoints = []
    for c in clusters:
        evs: List[Evidence] = c["evidences"]
        conditions = next((e.conditions for e in evs if e.conditions), "")
        viewpoints.append(
            Viewpoint(
                claim_text=c["claim_text"],
                evidences=evs,
                conditions=conditions,
            )
        )
    return viewpoints
