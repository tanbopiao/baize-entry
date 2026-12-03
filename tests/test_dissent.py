"""分歧并排算子测试：中立回退判营与原有立场判营并存。"""
import unittest

from baize.dissent import arrange_viewpoints
from baize.models import Evidence, Viewpoint


def _ev(url, stance="neutral"):
    return Evidence(source_url=url, source_name="s", publish_time="unknown",
                    claim_text="c", stance=stance)


class TestNeutralFallback(unittest.TestCase):
    """真实检索证据一律 neutral：按来源结构判营。"""

    def test_largest_cluster_becomes_majority(self):
        big = Viewpoint(claim_text="结论甲", evidences=[_ev("u1"), _ev("u2"), _ev("u3")])
        small = Viewpoint(claim_text="结论乙", evidences=[_ev("u4")])
        ordered = arrange_viewpoints([small, big])
        self.assertEqual(ordered[0].camp, "majority")
        self.assertEqual(ordered[0].claim_text, "结论甲")
        self.assertEqual(ordered[1].camp, "minority")

    def test_single_viewpoint_stays_neutral(self):
        solo = Viewpoint(claim_text="唯一结论", evidences=[_ev("u1")])
        ordered = arrange_viewpoints([solo])
        self.assertEqual(ordered[0].camp, "independent")   # 单一观点不判营

    def test_stance_labels_still_win(self):
        """有立场标签时走原逻辑，中立回退不介入。"""
        support = Viewpoint(claim_text="支持方", evidences=[_ev("u1", "support")])
        against = Viewpoint(claim_text="反对方", evidences=[_ev("u2", "against")])
        ordered = arrange_viewpoints([against, support])
        self.assertEqual(ordered[0].camp, "majority")
        self.assertEqual(ordered[1].camp, "opposition")


if __name__ == "__main__":
    unittest.main()


class TestTentativeConsensus(unittest.TestCase):
    """全部单一来源时共识档位应为 tentative，不虚称共识。"""

    def test_tentative_via_engine(self):
        from baize.pipeline import BaizeEngine
        from baize.retrieve import LocalCorpusAdapter

        corpus = [{"source_url": "https://example.org/a", "source_name": "A",
                   "publish_time": "2024", "claim_text": "咖啡与心血管获益相关",
                   "quote": "研究显示获益", "stance": "support"}]
        engine = BaizeEngine(adapters=[LocalCorpusAdapter(corpus)])
        ans = engine.answer("喝咖啡对健康有影响吗")
        self.assertEqual(ans.consensus, "tentative")
