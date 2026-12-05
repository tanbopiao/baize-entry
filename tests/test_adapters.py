"""真实检索适配器测试：全部离线，用固定报文测解析与降级，不打网络。"""
import unittest

from baize.adapters import (
    ArxivAdapter,
    CrossrefAdapter,
    ZhipuWebSearchAdapter,
    parse_arxiv_entry,
    parse_crossref_item,
    parse_zhipu_result,
)
from baize.models import Evidence

import json
import xml.etree.ElementTree as ET

_CROSSREF_ITEM = {
    "DOI": "10.1000/demo.1",
    "URL": "https://doi.org/10.1000/demo.1",
    "title": ["Coffee intake and health: <em>a review</em>"],
    "container-title": ["Journal of Demos"],
    "issued": {"date-parts": [[2024, 3, 1]]},
    "abstract": "<p> Moderate intake is <italic>associated</italic> with outcomes. </p>",
}

_ARXIV_ATOM = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>http://arxiv.org/abs/2401.00001v1</id>
    <title>Coffee and
           Health Outcomes</title>
    <summary>  We study coffee intake.
Effects are mixed.  </summary>
    <published>2024-01-15T00:00:00Z</published>
  </entry>
</feed>"""


class TestCrossrefParsing(unittest.TestCase):
    def test_item_to_evidence(self):
        ev = parse_crossref_item(_CROSSREF_ITEM)
        self.assertIsInstance(ev, Evidence)
        self.assertEqual(ev.source_name, "Journal of Demos")
        self.assertEqual(ev.publish_time, "2024")
        self.assertEqual(ev.source_url, "https://doi.org/10.1000/demo.1")
        self.assertEqual(ev.adapter, "crossref")
        self.assertEqual(ev.stance, "neutral")
        self.assertNotIn("<", ev.claim_text)          # JATS 标签已剥掉
        self.assertNotIn("<", ev.quote)

    def test_missing_fields_degrade(self):
        ev = parse_crossref_item({})
        self.assertEqual(ev.source_name, "Crossref")
        self.assertEqual(ev.publish_time, "unknown")
        self.assertEqual(ev.source_url, "")


class TestArxivParsing(unittest.TestCase):
    def test_entry_to_evidence(self):
        root = ET.fromstring(_ARXIV_ATOM)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        ev = parse_arxiv_entry(root.find("atom:entry", ns), ns)
        self.assertEqual(ev.source_name, "arXiv")
        self.assertEqual(ev.publish_time, "2024-01-15")
        self.assertEqual(ev.claim_text, "Coffee and Health Outcomes")   # 换行已压平
        self.assertTrue(ev.quote.startswith("We study coffee intake."))
        self.assertEqual(ev.adapter, "arxiv")


class TestGracefulFailure(unittest.TestCase):
    def test_unreachable_host_returns_empty(self):
        adapter = CrossrefAdapter(timeout=1)
        # 保留原方法，替换请求函数为必抛异常，验证降级路径
        import baize.adapters as mod

        original = mod._http_get_json

        def _boom(url, timeout):
            raise OSError("network down")

        mod._http_get_json = _boom
        try:
            self.assertEqual(adapter.search("coffee"), [])
            self.assertIn("OSError", adapter.last_error)
        finally:
            mod._http_get_json = original

    def test_arxiv_unreachable_returns_empty(self):
        adapter = ArxivAdapter(timeout=1)
        import baize.adapters as mod

        original = mod._http_get_text

        def _boom(url, timeout):
            raise OSError("network down")

        mod._http_get_text = _boom
        try:
            self.assertEqual(adapter.search("coffee"), [])
            self.assertIn("OSError", adapter.last_error)
        finally:
            mod._http_get_text = original


if __name__ == "__main__":
    unittest.main()

_ZHIPU_ITEM = {
    "title": "Coffee intake and <b>health</b>: a web review",
    "content": "  Moderate intake is associated with outcomes.  ",
    "link": "https://example.com/coffee-health",
    "media": "健康时报网",
    "publish_date": "2025-06-12",
}


class TestZhipuParsing(unittest.TestCase):
    def test_item_to_evidence(self):
        ev = parse_zhipu_result(_ZHIPU_ITEM)
        self.assertIsInstance(ev, Evidence)
        self.assertEqual(ev.source_url, "https://example.com/coffee-health")
        self.assertEqual(ev.source_name, "健康时报网")
        self.assertEqual(ev.publish_time, "2025-06-12")
        self.assertEqual(ev.claim_text, "Coffee intake and health : a web review")  # 标签已剥掉（标签位替换为空格）
        self.assertTrue(ev.quote.startswith("Moderate intake"))
        self.assertEqual(ev.adapter, "zhipu-web")
        self.assertEqual(ev.stance, "neutral")

    def test_missing_fields_degrade(self):
        ev = parse_zhipu_result({})
        self.assertEqual(ev.source_name, "智谱搜索")
        self.assertEqual(ev.publish_time, "unknown")
        self.assertEqual(ev.source_url, "")


class TestZhipuAdapter(unittest.TestCase):
    def _patch_post(self, replacement):
        import baize.adapters as mod
        original = mod._http_post_json
        mod._http_post_json = replacement
        return original

    def test_missing_credentials_returns_empty_without_network(self):
        adapter = ZhipuWebSearchAdapter(api_key="")
        import os
        saved = os.environ.pop("BAIZE_ZHIPU_API_KEY", None)
        calls = []
        original = self._patch_post(lambda *a, **k: calls.append(a) or (_ for _ in ()).throw(AssertionError("不应发起网络请求")))
        try:
            self.assertEqual(adapter.search("coffee"), [])
            self.assertIn("missing_credentials", adapter.last_error)
            self.assertEqual(calls, [])
        finally:
            mod = __import__("baize.adapters", fromlist=["_"])
            mod._http_post_json = original
            if saved is not None:
                os.environ["BAIZE_ZHIPU_API_KEY"] = saved

    def test_network_failure_degrades_to_empty(self):
        adapter = ZhipuWebSearchAdapter(api_key="dummy")
        import baize.adapters as mod

        def _boom(url, payload, api_key, timeout):
            raise OSError("network down")

        original = self._patch_post(_boom)
        try:
            self.assertEqual(adapter.search("coffee"), [])
            self.assertIn("OSError", adapter.last_error)
        finally:
            mod._http_post_json = original

    def test_query_clipped_and_payload_shape(self):
        adapter = ZhipuWebSearchAdapter(api_key="dummy", max_results=3)
        captured = {}

        def _fake(url, payload, api_key, timeout):
            captured.update(url=url, payload=payload, key=api_key)
            return {"search_result": [dict(_ZHIPU_ITEM)]}

        original = self._patch_post(_fake)
        try:
            evs = adapter.search("这是一个远超七十个字符的查询" * 10)
            self.assertEqual(len(evs), 1)
            self.assertTrue(captured["url"].endswith("/api/paas/v4/web_search"))
            self.assertEqual(captured["payload"]["search_query"][:1], "这")
            self.assertLessEqual(len(captured["payload"]["search_query"]), 70)
            self.assertEqual(captured["payload"]["count"], 3)
            self.assertEqual(captured["payload"]["search_engine"], "search_std")
            self.assertEqual(captured["key"], "dummy")   # 凭据只经请求头注入
            self.assertNotIn("api_key", captured["payload"])
        finally:
            import baize.adapters as mod
            mod._http_post_json = original

    def test_env_key_injection(self):
        import os
        os.environ["BAIZE_ZHIPU_API_KEY"] = "env-key"
        try:
            adapter = ZhipuWebSearchAdapter()
            self.assertEqual(adapter.api_key, "env-key")
        finally:
            del os.environ["BAIZE_ZHIPU_API_KEY"]

    def test_full_pipeline_with_zhipu_route(self):
        """多路检索→聚类→证据挂接→可信度分级：智谱路接入后全链路仍成立。"""
        from baize.pipeline import BaizeEngine

        class _ScriptedZhipu(ZhipuWebSearchAdapter):
            def __init__(self):
                super().__init__(api_key="dummy")
                self.last_error = ""

            def search(self, query):
                return [
                    parse_zhipu_result(dict(_ZHIPU_ITEM)),
                    parse_zhipu_result({**_ZHIPU_ITEM, "title": "咖啡摄入与健康的另一项综述",
                                        "link": "https://example.com/alt", "media": "科普中国",
                                        "content": "多数研究认为适量饮用与风险降低相关。"}),
                ]

        engine = BaizeEngine(adapters=[_ScriptedZhipu()])
        answer = engine.answer("喝咖啡对健康有影响吗")
        self.assertTrue(answer.viewpoints)          # 有观点产出
        for vp in answer.viewpoints:
            for e in vp.evidences:
                self.assertEqual(e.adapter, "zhipu-web")   # 证据挂接来自智谱路
        self.assertIn(answer.consensus, ("consensus", "disputed", "tentative", "insufficient"))

