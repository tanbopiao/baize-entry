"""白泽演示：用内置示例语料跑一遍完整流程。

运行：python examples/demo.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from baize.pipeline import BaizeEngine  # noqa: E402
from baize.retrieve import LocalCorpusAdapter  # noqa: E402

CORPUS = [
    {
        "source_url": "https://example.org/study-a",
        "source_name": "示例研究A",
        "publish_time": "2025-06-01",
        "claim_text": "适量饮用咖啡与较低心血管疾病风险相关",
        "quote": "每日1-2杯咖啡人群心血管风险更低",
        "conditions": "适量（每日1-2杯）",
        "stance": "support",
    },
    {
        "source_url": "https://example.org/study-b",
        "source_name": "示例研究B",
        "publish_time": "2025-08-15",
        "claim_text": "适量饮用咖啡与较低心血管疾病风险相关",
        "quote": "咖啡摄入与心血管获益存在关联",
        "conditions": "适量饮用",
        "stance": "support",
    },
    {
        "source_url": "https://example.org/study-c",
        "source_name": "示例研究C",
        "publish_time": "2025-09-20",
        "claim_text": "过量咖啡因摄入与焦虑和睡眠障碍相关",
        "quote": "高剂量咖啡因组焦虑评分升高",
        "conditions": "过量摄入",
        "stance": "against",
    },
]


def main():
    engine = BaizeEngine(adapters=[LocalCorpusAdapter(CORPUS)])
    for question in ("喝咖啡对健康有影响吗", "喝咖啡对健康有影响吗？"):
        print("=" * 60)
        print(f"问题：{question}")
        print(json.dumps(engine.answer(question).to_dict(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
