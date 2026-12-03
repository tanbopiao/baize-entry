"""白泽 · 多路检索算子。

设计：检索能力通过 SourceAdapter 适配器注入，引擎本身不绑定任何
具体检索服务、不持有任何凭据。使用方按自己的开放平台 API 实现
适配器（如网络搜索、本地语料、知识库），多路结果合并去重。

边界：只负责取回证据与去重，不判断证据可信度（那是分级算子的事）。
"""
from typing import Dict, List, Sequence

from .models import Evidence
from .textops import bigrams


class SourceAdapter:
    """检索适配器接口。子类实现 search(query) -> List[Evidence]。"""

    name = "adapter"

    def search(self, query: str) -> List[Evidence]:
        raise NotImplementedError


class LocalCorpusAdapter(SourceAdapter):
    """示例适配器：内置小语料，按关键词命中（查询的字符二元组
    出现在语料文本中即命中）。

    仅用于演示与自测；生产环境请替换为真实检索服务适配器。
    """

    name = "local-corpus"

    def __init__(self, corpus: Sequence[Dict]):
        # corpus 每项字段：source_url/source_name/publish_time/claim_text/
        #               quote/conditions/stance
        self.corpus = list(corpus)
        self.calls = 0  # 检索调用计数，供追问留痕自测使用

    def search(self, query: str) -> List[Evidence]:
        self.calls += 1
        hits = []
        for item in self.corpus:
            if self._match(query, item):
                hits.append(
                    Evidence(
                        source_url=item["source_url"],
                        source_name=item["source_name"],
                        publish_time=item.get("publish_time", "unknown"),
                        claim_text=item["claim_text"],
                        quote=item.get("quote", ""),
                        conditions=item.get("conditions", ""),
                        stance=item.get("stance", "neutral"),
                        adapter=self.name,
                    )
                )
        return hits

    @staticmethod
    def _match(query: str, item: Dict) -> bool:
        text = item["claim_text"] + item.get("quote", "")
        return any(g in text for g in bigrams(query))


def multi_retrieve(sub_questions: Sequence[str], adapters: Sequence[SourceAdapter]) -> List[Evidence]:
    """多路检索：每个子问题过每一路适配器，按 (来源, 结论) 去重合并。"""
    seen = set()
    merged: List[Evidence] = []
    for sq in sub_questions:
        for adapter in adapters:
            for ev in adapter.search(sq):
                if ev.source_key in seen:
                    continue
                seen.add(ev.source_key)
                merged.append(ev)
    return merged
