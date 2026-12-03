"""白泽 · 数据模型：证据、观点、答案。

所有算子共享同一套最小数据结构，纯标准库，无第三方依赖。
"""
from dataclasses import dataclass, field
from typing import List


@dataclass
class Evidence:
    """一条证据：某来源在某时间主张了某个结论。"""

    source_url: str                 # 原始来源链接，点开即可核对
    source_name: str                # 来源名称
    publish_time: str               # 发布时间（原样保留，缺省为 "unknown"）
    claim_text: str                 # 该来源主张的结论
    quote: str = ""                 # 关键原文摘录
    conditions: str = ""            # 适用条件（如"适量""成人"），不把有条件结论说成绝对
    stance: str = "neutral"         # 相对问题立场的支持/反对/中立：support/against/neutral
    adapter: str = ""               # 来自哪一路检索

    @property
    def source_key(self) -> tuple:
        return (self.source_url, self.claim_text)


@dataclass
class Viewpoint:
    """一个观点：聚类后的结论组，挂接全部支撑证据。"""

    claim_text: str
    evidences: List[Evidence] = field(default_factory=list)
    conditions: str = ""
    credibility: str = "single_source"   # multi_source_consistent / single_source / disputed
    camp: str = "independent"            # majority / minority / opposition / neutral


@dataclass
class Answer:
    """一次回答：分歧并排的观点列表 + 共识程度标注。"""

    question: str
    viewpoints: List[Viewpoint] = field(default_factory=list)
    consensus: str = "insufficient"      # consensus / disputed / tentative / insufficient
    reused: bool = False                 # 是否沿用追问留痕中的已核验结论

    def to_dict(self) -> dict:
        return {
            "question": self.question,
            "consensus": self.consensus,
            "reused": self.reused,
            "viewpoints": [
                {
                    "claim": vp.claim_text,
                    "credibility": vp.credibility,
                    "camp": vp.camp,
                    "conditions": vp.conditions,
                    "evidences": [
                        {
                            "source_name": e.source_name,
                            "source_url": e.source_url,
                            "publish_time": e.publish_time,
                            "quote": e.quote,
                            "stance": e.stance,
                        }
                        for e in vp.evidences
                    ],
                }
                for vp in self.viewpoints
            ],
        }
