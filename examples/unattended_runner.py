"""白泽 · 无人值守演示运行器。

参考「报销保卫战」的无人值守形态：班次自动跑演示问题集，
每轮生成带时间戳的运行记录（含每题的结构化答案与自测结果），
写入 demo/demo_data.json 供演示页读取——全程无人工操作。

用法：
    python examples/unattended_runner.py            # 跑一轮，写记录
    python examples/unattended_runner.py --keep 20  # 保留最近 20 轮

演示模式说明：当前使用内置示例语料（demo_corpus.py）；接入真实
检索适配器后，本运行器无需改动——换 adapters 即可。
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


def run_self_test() -> dict:
    """跑一遍仓库自测，返回 {total, failures}。"""
    suite = unittest.defaultTestLoader.discover(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tests")
    )
    result = unittest.TextTestRunner(verbosity=0).run(suite)
    return {"total": result.testsRun, "failures": len(result.failures) + len(result.errors)}


def run_once() -> dict:
    """跑一轮演示：五题全链路 + 自测，返回本轮运行记录。"""
    started = time.time()
    adapter = LocalCorpusAdapter(DEMO_CORPUS)
    engine = BaizeEngine(adapters=[adapter])

    questions = []
    for q in DEMO_QUESTIONS:
        answer = engine.answer(q)
        questions.append({"question": q, **answer.to_dict()})

    self_test = run_self_test()
    return {
        "run_id": time.strftime("%Y-%m-%dT%H:%M:%S+08:00"),
        "mode": "demo-corpus",  # 接入真实检索后改为 "live-retrieval"
        "duration_ms": round((time.time() - started) * 1000),
        "self_test": self_test,
        "questions": questions,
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

    record = run_once()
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
