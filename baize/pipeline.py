"""白泽 · 答案引擎：全流程编排。

问题解析 → 多路检索 → 观点聚类 → 证据挂接 → 可信度分级
→ 分歧并排 → 追问留痕。

用法：
    from baize.pipeline import BaizeEngine
    from baize.retrieve import LocalCorpusAdapter

    engine = BaizeEngine(adapters=[LocalCorpusAdapter(my_corpus)])
    answer = engine.answer("喝咖啡对健康有影响吗")
    print(answer.to_dict())
"""
from typing import List, Sequence

from .cluster import cluster_evidences
from .credibility import grade_viewpoints
from .dissent import arrange_viewpoints
from .evidence import align_clusters
from .followup import FollowupMemory
from .models import Answer
from .parse import parse_question
from .retrieve import SourceAdapter, multi_retrieve


class BaizeEngine:
    """白泽答案引擎。检索能力由适配器注入，引擎不持有凭据。"""

    def __init__(self, adapters: Sequence[SourceAdapter]):
        if not adapters:
            raise ValueError("至少需要一个检索适配器")
        self.adapters: List[SourceAdapter] = list(adapters)
        self.memory = FollowupMemory()

    def answer(self, question: str) -> Answer:
        # 1) 追问留痕：相似问题直接沿用已核验结论
        cached = self.memory.lookup(question)
        if cached is not None:
            cached.reused = True
            return cached

        # 2) 问题解析
        parsed = parse_question(question)

        # 3) 多路检索
        evidences = multi_retrieve(parsed["sub_questions"], self.adapters)

        # 4) 观点聚类 → 5) 证据挂接 → 6) 可信度分级 → 7) 分歧并排
        viewpoints = align_clusters(cluster_evidences(evidences))
        grade_viewpoints(viewpoints)
        ordered = arrange_viewpoints(viewpoints)

        # 8) 共识程度标注
        if not ordered:
            consensus = "insufficient"
        elif any(vp.credibility == "disputed" for vp in ordered):
            consensus = "disputed"
        elif any(vp.credibility == "multi_source_consistent" for vp in ordered):
            consensus = "consensus"
        else:
            # 有观点但全部单一来源：不足以称共识，标注为待核证
            consensus = "tentative"

        ans = Answer(question=parsed["question"], viewpoints=ordered, consensus=consensus)
        self.memory.remember(parsed["question"], ans)
        return ans
