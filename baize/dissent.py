"""白泽 · 分歧并排算子。

把观点按立场分营并排呈现：支持、反对、补充各占一区，
组内按证据数量排序；来源多者为多数派（majority），
同立场其余为少数派（minority），对立立场为反对区（opposition）。

边界：只排序不折中——不输出「综合两方」的调和结论，
分歧点是什么、各方依据是什么，原样并排给用户。
"""
from typing import List

from .models import Viewpoint

_CAMP_ORDER = {"majority": 0, "minority": 1, "opposition": 2, "neutral": 3}


def arrange_viewpoints(viewpoints: List[Viewpoint]) -> List[Viewpoint]:
    """标注阵营并排序：多数派 → 少数派 → 反对区 → 中立补充。

    中立回退：真实检索适配器拿到的证据不带立场标签（一律 neutral），
    此时按来源结构判营——不同来源最多者为多数意见，其余为少数意见。
    分歧依然并排呈现，只是阵营由来源结构而非立场词判定。
    """
    support_groups = [vp for vp in viewpoints if any(e.stance == "support" for e in vp.evidences)]
    opposition_groups = [vp for vp in viewpoints if any(e.stance == "against" for e in vp.evidences)]
    neutral_only = not support_groups and not opposition_groups

    if neutral_only and len(viewpoints) > 1:
        top = max(viewpoints, key=lambda vp: len({e.source_url for e in vp.evidences}))
        top.camp = "majority"
        for vp in viewpoints:
            if vp is not top:
                vp.camp = "minority"
        return sorted(viewpoints, key=lambda vp: _CAMP_ORDER.get(vp.camp, 9))

    # 支持区内：证据来源最多者为多数派，其余为少数派
    if support_groups:
        top = max(support_groups, key=lambda vp: len({e.source_url for e in vp.evidences}))
        top.camp = "majority"
        for vp in support_groups:
            if vp is not top:
                vp.camp = "minority"
    for vp in opposition_groups:
        vp.camp = "opposition"

    return sorted(viewpoints, key=lambda vp: _CAMP_ORDER.get(vp.camp, 9))
