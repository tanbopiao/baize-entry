"""白泽 · 无人值守演示运行器。

参考「报销保卫战」的无人值守形态：班次自动跑演示问题集，
每轮生成带时间戳的运行记录（含每题的结构化答案与自测结果），
写入 demo/demo_data.json 供演示页读取——全程无人工操作。

用法：
    python examples/unattended_runner.py            # 跑一轮，写记录
    python examples/unattended_runner.py --keep 20  # 保留最近 20 轮
    python examples/unattended_runner.py --live     # 实况模式：走真实检索

演示模式说明：默认使用内置示例语料（demo_corpus.py）；加 --live
切换为真实检索（Crossref + arXiv 公开 API），运行器其余逻辑不变。
"""
import json
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from baize.pipeline import BaizeEngine  # noqa: E402
from baize.retrieve import LocalCorpusAdapter  # noqa: E402
from examples.demo_corpus import DEMO_CORPUS, DEMO_QUESTIONS  # noqa: E402

DEMO_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "demo")
DATA_FILE = os.path.join(DEMO_DIR, "demo_data.json")
DEFAULT_KEEP = 20

# 实况模式的检索词：与演示五题同主题，用英文保证文献源命中率
LIVE_QUESTIONS = [
    "Does coffee consumption affect cardiovascular health",
    "Should antipyretics be given promptly to febrile children",
    "Is monosodium glutamate harmful to health",
    "Does drinking eight glasses of water a day improve health",
    "Does aspirin prevent heart disease in healthy adults",
]


def run_self_test() -> dict:
    """跑一遍仓库自测，返回 {total, failures}。"""
    suite = unittest.defaultTestLoader.discover(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tests")
    )
    result = unittest.TextTestRunner(verbosity=0).run(suite)
    return {"total": result.testsRun, "failures": len(result.failures) + len(result.errors)}


def run_once(live: bool = False) -> dict:
    """跑一轮演示：五题全链路 + 自测，返回本轮运行记录。"""
    started = time.time()
    if live:
        from baize.adapters import ArxivAdapter, CrossrefAdapter

        # 实况模式：真实检索（公开学术 API，无需凭据），
        # 检索词用英文以保证文献源命中率
        adapters = [CrossrefAdapter(max_results=4), ArxivAdapter(max_results=3)]
        questions = LIVE_QUESTIONS
    else:
        adapters = [LocalCorpusAdapter(DEMO_CORPUS)]
        questions = DEMO_QUESTIONS

    engine = BaizeEngine(adapters=adapters)

    results = []
    for q in questions:
        answer = engine.answer(q)
        results.append({"question": q, **answer.to_dict()})

    self_test = run_self_test()
    return {
        "run_id": time.strftime("%Y-%m-%dT%H:%M:%S+08:00"),
        "mode": "live-retrieval" if live else "demo-corpus",
        "duration_ms": round((time.time() - started) * 1000),
        "self_test": self_test,
        "questions": results,
    }


def load_history() -> list:
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f).get("runs", [])
    return []


def save_history(runs: list, keep: int) -> None:
    os.makedirs(DEMO_DIR, exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({"runs": runs[-keep:]}, f, ensure_ascii=False, indent=2)


def main() -> int:
    keep = DEFAULT_KEEP
    if "--keep" in sys.argv:
        keep = int(sys.argv[sys.argv.index("--keep") + 1])
    live = "--live" in sys.argv

    record = run_once(live=live)
    history = load_history()
    history.append(record)
    save_history(history, keep)

    ok = record["self_test"]["failures"] == 0
    print(f"[{record['run_id']}] mode={record['mode']} "
          f"questions={len(record['questions'])} "
          f"self_test={record['self_test']['total']}/{record['self_test']['failures']} failures "
          f"duration={record['duration_ms']}ms -> {'OK' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
