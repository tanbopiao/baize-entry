"""真实检索适配器测试：全部离线，用固定报文测解析与降级，不打网络。"""
import unittest

from baize.adapters import ArxivAdapter, CrossrefAdapter, parse_arxiv_entry, parse_crossref_item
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
