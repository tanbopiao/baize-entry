"""白泽 · 全流程自测。

覆盖：问题解析、多路检索去重、观点聚类、可信度分级、
分歧并排、追问留痕（不重复检索）。
运行：python -m unittest discover -s tests -v
"""
import unittest

from baize.models import Evidence
from baize.parse import parse_question
from baize.pipeline import BaizeEngine
from baize.retrieve import LocalCorpusAdapter, multi_retrieve
from baize.textops import jaccard

# 演示语料：「咖啡与健康」存在真实分歧的小样本
COFFEE_CORPUS = [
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


class TestTextOps(unittest.TestCase):
    def test_jaccard_identical(self):
        self.assertEqual(jaccard("咖啡有益健康", "咖啡有益健康"), 1.0)

    def test_jaccard_disjoint(self):
        self.assertEqual(jaccard("咖啡", "量子力学"), 0.0)


class TestParse(unittest.TestCase):
    def test_contested_marker(self):
        parsed = parse_question("喝咖啡对健康有影响吗")
        self.assertTrue(parsed["contested"])

    def test_split_on_separator(self):
        parsed = parse_question("咖啡对心血管的影响以及咖啡因与睡眠的关系")
        self.assertEqual(len(parsed["sub_questions"]), 2)

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            parse_question("   ")


class TestRetrieve(unittest.TestCase):
    def test_multi_retrieve_dedup(self):
        adapter = LocalCorpusAdapter(COFFEE_CORPUS)
        evs = multi_retrieve(["咖啡对健康的影响"], [adapter])
        keys = [e.source_key for e in evs]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(len(evs), 3)


class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.adapter = LocalCorpusAdapter(COFFEE_CORPUS)
        self.engine = BaizeEngine(adapters=[self.adapter])

    def test_full_flow_disputed(self):
        ans = self.engine.answer("喝咖啡对健康有影响吗")
        d = ans.to_dict()
        self.assertEqual(ans.consensus, "disputed")
        self.assertFalse(ans.reused)
        # 支持与反对观点都在场，不折中
        camps = {vp.camp for vp in ans.viewpoints}
        self.assertIn("opposition", camps)
        # 多来源一致的观点被正确分级（争议问题下全体标 disputed）
        self.assertTrue(all(vp.credibility == "disputed" for vp in ans.viewpoints))
        # 每条观点都挂了来源
        for vp in ans.viewpoints:
            self.assertTrue(vp.evidences)

    def test_followup_no_repeat_search(self):
        q = "喝咖啡对健康有影响吗"
        self.engine.answer(q)
        calls_before = self.adapter.calls
        ans2 = self.engine.answer("喝咖啡对健康有影响吗？")  # 追问同题
        self.assertTrue(ans2.reused)
        self.assertEqual(self.adapter.calls, calls_before)  # 未重复检索

    def test_time_sensitive_bypasses_cache(self):
        self.engine.answer("喝咖啡对健康有影响吗")
        calls_before = self.adapter.calls
        self.engine.answer("现在喝咖啡对健康有影响吗")
        self.assertGreater(self.adapter.calls, calls_before)

    def test_insufficient_evidence(self):
        empty_engine = BaizeEngine(adapters=[LocalCorpusAdapter([])])
        ans = empty_engine.answer("量子引力理论哪个分支正确")
        self.assertEqual(ans.consensus, "insufficient")

    def test_no_adapters_raises(self):
        with self.assertRaises(ValueError):
            BaizeEngine(adapters=[])


if __name__ == "__main__":
    unittest.main()
