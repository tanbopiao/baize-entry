"""白泽 · 命令行入口。

用法：
    python -m baize "喝咖啡对健康有影响吗"              # 真实检索（Crossref + arXiv）
    python -m baize "问题" --json                      # 结构化输出
    python -m baize "问题" --crossref-only             # 只走 Crossref 一路
    python -m baize "问题" --rows 8                    # 每路取 8 条

真实检索使用公开学术 API（无需凭据）；网络失败时该路降级为空，
其余路照常。输出永远保留分歧原话与来源链接，点开即可核对。
"""
import argparse
import json
import sys

from .adapters import ArxivAdapter, CrossrefAdapter
from .pipeline import BaizeEngine
from .retrieve import LocalCorpusAdapter

_CAMP_LABEL = {"majority": "多数意见", "minority": "少数意见", "opposition": "反对意见", "neutral": "中立补充", "independent": "独立观点"}
_CONSENSUS_LABEL = {
    "consensus": "共识（多来源一致）",
    "disputed": "存在分歧",
    "tentative": "证据单薄，待更多来源核证",
    "insufficient": "证据不足",
}


def build_engine(args: argparse.Namespace) -> BaizeEngine:
    adapters = []
    if not args.arxiv_only:
        adapters.append(CrossrefAdapter(max_results=args.rows))
    if not args.crossref_only:
        adapters.append(ArxivAdapter(max_results=args.rows))
    if args.local:
        corpus = json.load(open(args.local, encoding="utf-8"))
        adapters.append(LocalCorpusAdapter(corpus if isinstance(corpus, list) else corpus.get("corpus", [])))
    if not adapters:
        raise SystemExit("至少启用一路检索：--crossref-only / --arxiv-only / --local")
    return BaizeEngine(adapters=adapters)


def render(answer) -> str:
    lines = [f"问题：{answer.question}", f"共识程度：{_CONSENSUS_LABEL.get(answer.consensus, answer.consensus)}", ""]
    if not answer.viewpoints:
        lines.append("（未取到足够证据——白泽宁可说不知道，也不硬凑答案。）")
        return "\n".join(lines)
    for vp in answer.viewpoints:
        lines.append(f"[{_CAMP_LABEL.get(vp.camp, vp.camp)}] {vp.claim_text}")
        if vp.conditions:
            lines.append(f"  适用条件：{vp.conditions}")
        for e in vp.evidences:
            quote = f"「{e.quote}」" if e.quote else ""
            lines.append(f"  - {e.source_name} · {e.publish_time} {quote}")
            lines.append(f"    {e.source_url}")
        lines.append("")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="baize", description="白泽 · 可查证的知识入口")
    parser.add_argument("question", help="要查证的问题")
    parser.add_argument("--json", action="store_true", help="输出结构化 JSON")
    parser.add_argument("--crossref-only", action="store_true", help="只走 Crossref 一路")
    parser.add_argument("--arxiv-only", action="store_true", help="只走 arXiv 一路")
    parser.add_argument("--local", metavar="FILE", help="追加一路本地语料适配器（JSON 文件）")
    parser.add_argument("--rows", type=int, default=5, help="每路检索取多少条（默认 5）")
    args = parser.parse_args(argv)

    engine = build_engine(args)
    answer = engine.answer(args.question)

    if args.json:
        print(json.dumps(answer.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(render(answer))
    return 0


if __name__ == "__main__":
    sys.exit(main())
