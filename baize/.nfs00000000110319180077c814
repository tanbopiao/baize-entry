"""白泽 · 可信度分级算子。

分级规则（保守优先）：
- 同一观点被 ≥2 个不同来源支持 → multi_source_consistent（多来源一致）
- 仅 1 个来源 → single_source（单一来源）
- 同一问题下同时存在支持与反对立场的观点 → 全部标 disputed（存在争议）

边界：只按来源数量与立场冲突分级，不评估来源权威性；
权威性加权留给使用方在适配器层自行扩展。
"""
from typing import List

from .models import Viewpoint


def grade_viewpoints(viewpoints: List[Viewpoint]) -> List[Viewpoint]:
    """为每条观点标注可信度等级，并返回观点列表。"""
    for vp in viewpoints:
        distinct_sources = {e.source_url for e in vp.evidences}
        vp.credibility = "multi_source_consistent" if len(distinct_sources) >= 2 else "single_source"

    stances = {e.stance for vp in viewpoints for e in vp.evidences}
    if "support" in stances and "against" in stances:
        for vp in viewpoints:
            vp.credibility = "disputed"
    return viewpoints
