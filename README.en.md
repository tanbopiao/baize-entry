# Baize · Verifiable Knowledge Entry

> Baize (白泽) is the legendary beast that "knows the name of everything and recognizes all it sees."
> Ask one question, get an answer with an evidence chain: every claim is tagged with its original source and applicable conditions,
> opposing viewpoints on the same question are shown side by side, and points of disagreement are plain to see.

[中文](README.md) | English

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Evolution Kernel](https://github.com/tanbopiao/baize-entry/actions/workflows/evolution.yml/badge.svg)](https://github.com/tanbopiao/baize-entry/actions/workflows/evolution.yml)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-11%2F11%20passing-brightgreen.svg)](tests/)
[![Deps](https://img.shields.io/badge/dependencies-zero-success.svg)](#design-principles)

*A Yuanshu (元枢) project.*

This repository is watched over by an [automated evolution kernel](docs/evolution/LEDGER.md): hourly public-surface inspection and health checks, with the evolution ledger appended in real time and fully auditable.

## Why Baize

The biggest pain point of AI answers to knowledge questions is not "no answer" but "sounds plausible, yet no source to check":
missing sources, conditional claims stated as absolute truths, minority opinions dressed up as consensus.
Users have no way to judge how much to trust it, so they search again themselves.

Baize makes "verifiability" the product core:

- **Evidence-chained answers**: every claim comes with the original source link, publish time, and applicable conditions — one click to check the original text;
- **Disagreements side by side**: differing views on the same question (minority included) are shown in separate sections with each side's evidence and degree of consensus — no quiet middle-ground blending;
- **Credibility labels**: distinguishes "multi-source consistent", "single source", and "disputed" — uncertainty is never stated as certainty;
- **Follow-up memory**: in a chain of follow-up questions, verified facts are remembered — no redundant re-searching, no self-contradiction.

## What Baize Is Not

| | Ordinary search / Q&A | Typical RAG | Baize |
|---|---|---|---|
| Conclusion | A pile of links; judge yourself | One fluent answer | A set of side-by-side viewpoints |
| Sources | Check each link yourself | Often omitted or blended into prose | Attached claim by claim, one click to verify |
| Disagreement | Buried in ranking | Blended into "on one hand… on the other hand" | Shown as-is, side by side, unblended |
| Uncertain matters | Invisible | Stated as if certain | Explicitly labeled "disputed" |
| Follow-up | Search from scratch | May contradict itself | Reuses verified facts, labeled |

In one sentence: Baize does not conclude for you. It lays out "who said what, under what conditions, when" and hands the judgment back to you.

## What Real Output Looks Like

```json
{
  "question": "喝咖啡对健康有影响吗",
  "consensus": "disputed",
  "viewpoints": [
    {
      "claim": "适量饮用咖啡与较低心血管疾病风险相关",
      "credibility": "disputed",
      "camp": "majority",
      "conditions": "适量（每日1-2杯）",
      "evidences": [
        {"source_name": "示例研究A", "source_url": "https://example.org/study-a",
         "publish_time": "2025-06-01", "quote": "每日1-2杯咖啡人群心血管风险更低"}
      ]
    },
    {
      "claim": "过量咖啡因摄入与焦虑和睡眠障碍相关",
      "credibility": "disputed",
      "camp": "opposition",
      "conditions": "过量摄入",
      "evidences": [
        {"source_name": "示例研究C", "source_url": "https://example.org/study-c",
         "publish_time": "2025-09-20", "quote": "高剂量咖啡因组焦虑评分升高"}
      ]
    }
  ]
}
```

Three things to notice: both camps are present, each with its own sources; conditions like "moderate" and "excessive" travel with the claims; and the whole question is labeled `disputed` — contested matters are never stated as settled.

## Quick Start

```bash
git clone https://github.com/tanbopiao/baize-entry.git
cd baize-entry
python -m unittest discover -s tests -v   # self-test
python examples/demo.py                    # demo
```

Zero third-party dependencies (Python 3.8+, standard library only).

## Up and Running in One Minute

```python
from baize.pipeline import BaizeEngine
from baize.retrieve import LocalCorpusAdapter

# Retrieval capability is injected via adapters: local corpus, web search, knowledge bases all work
engine = BaizeEngine(adapters=[LocalCorpusAdapter(my_corpus)])

answer = engine.answer("喝咖啡对健康有影响吗")
print(answer.consensus)   # disputed
for vp in answer.viewpoints:
    print(vp.camp, vp.credibility, vp.claim_text)
    for e in vp.evidences:
        print("   ↳", e.source_name, e.publish_time, e.source_url)
```

## Questions Worth Trying

The following questions all carry real disagreement and work well as acceptance baselines once real retrieval is connected:

1. Does coffee affect health (side-by-side disagreement + disputed)
2. Should a child with fever take antipyretics immediately (applicable-conditions labeling)
3. Is MSG really harmful (multi-source consistency vs. keeping the minority view)
4. Is eight glasses of water a day healthy (tracing a popular claim to its source)
5. Can aspirin prevent heart disease (full-chain end-to-end demo)

See [ARCHITECTURE.md](ARCHITECTURE.md) for the architecture logic and [docs/ROADMAP.md](docs/ROADMAP.md) for the roadmap.

## Real Retrieval

The engine is not bound to any retrieval service; the repository ships three real adapters (standard-library implementations):

- **Crossref**: journal paper titles, abstracts, and DOI links (public API, no credentials);
- **arXiv**: preprint titles, abstracts, and full-text links (public API, no credentials);
- **Zhipu web search**: a general web-search route (optional, credentials required — see below).

Verify a question from the command line:

```bash
python -m baize "Does coffee consumption affect health outcomes"
python -m baize "问题" --json          # structured output
python -m baize "问题" --rows 8        # 8 results per route
```

Or use it as a library:

```python
from baize.pipeline import BaizeEngine
from baize.adapters import CrossrefAdapter, ArxivAdapter

engine = BaizeEngine(adapters=[CrossrefAdapter(), ArxivAdapter()])
answer = engine.answer("Does coffee consumption affect health outcomes")
```

When the network fails, that route degrades to empty results while the others continue — the round is never interrupted.

### Bring Your Own Web-Search Route (Credential Injection)

The repository also ships a Zhipu open-platform Web Search adapter (`ZhipuWebSearchAdapter`)
that feeds general web results into the evidence chain. Following the "engine holds no credentials" principle:
keys are injected at runtime by the user (constructor argument or environment variable), never written to disk or committed;
without credentials or on failure, that route degrades and is skipped automatically while the others continue.

```bash
export BAIZE_ZHIPU_API_KEY="your-key"    # inject it yourself; never commit it
```

```python
from baize.pipeline import BaizeEngine
from baize.adapters import CrossrefAdapter, ArxivAdapter, ZhipuWebSearchAdapter

engine = BaizeEngine(adapters=[
    CrossrefAdapter(), ArxivAdapter(),
    ZhipuWebSearchAdapter(),          # reads BAIZE_ZHIPU_API_KEY automatically
])
answer = engine.answer("喝咖啡对健康有影响吗")
```

Note: Zhipu web search is a pay-per-call open-platform service (about CNY 0.01 per `search_std` call), borne by the user;
queries over 70 characters are truncated automatically (API limit);
any other open-platform search API can be plugged in the same way by subclassing `SourceAdapter`.
Consensus has four levels: `consensus` (multi-source consistent) / `disputed` (contested) /
`tentative` (thin evidence, pending verification) / `insufficient` (not enough evidence) —
never claim consensus from single sources alone.

## Unattended Demo

Following the "scheduled-shift automatic run" pattern, the repository ships an unattended runner:

```bash
python examples/unattended_runner.py            # one round, writes a record
python examples/unattended_runner.py --keep 20  # keep the latest 20 rounds
python examples/unattended_runner.py --live     # live mode: real retrieval
```

Each round runs the full five-question pipeline plus self-tests and appends a timestamped record to
`demo/demo_data.json` (latest 20 rounds kept), with no human steps.
The companion [live demo page](https://huodouai.com/whitepaper/baize-demo-20261203.html)
reads that file and renders: a pulse of cumulative rounds, the latest round's side-by-side disagreements with evidence chains, and the run ledger.

The default demo mode uses built-in sample data (evidence from example.org sample entries);
add `--live` to switch to live mode over Crossref + arXiv real retrieval — no other changes needed.

## Design Principles

1. **Engine holds no credentials**: retrieval capability is injected via `SourceAdapter` adapters; what services to connect is the user's call;
2. **Standard library only**: core operators have zero third-party dependencies, easy to audit and embed;
3. **Rank, never blend**: disagreement presentation keeps each side's original words and evidence; no reconciled conclusions are emitted;
4. **Label what is reused**: when reusing verified conclusions, mark them explicitly as `reused` — old answers never masquerade as fresh searches;
5. **Say "uncertain" when uncertain**: with insufficient evidence, return `insufficient` — never force an answer.

## Mascot · Baize

Baize now has its own mascot — the little guardian beast from the *Classic of Mountains and Seas* who "knows all things and keeps watch over every being". The design baseline is locked in [`docs/mascot/`](docs/mascot/): the character sheet (`baize-mascot-sheet.png`) and the standing portrait (`baize-mascot.png`). Future artwork must be derived from these locked baselines (image-to-image only), so the little beast stays recognizable wherever it shows up. A first sticker set (12 poses, led by the "Check the Source" sticker below) is also locked as the sticker-layer baseline.

<p align="center">
  <img src="docs/mascot/baize-mascot.png" width="360" alt="Baize mascot">
</p>

<p align="center">
  <img src="docs/mascot/baize-sticker-chayouchuzu.png" width="180" alt="Baize sticker: Check the Source">
</p>

## Community and Contributing

- For security issues, see [SECURITY.md](SECURITY.md);
- To contribute, see [CONTRIBUTING.md](CONTRIBUTING.md) — new operators must include boundary notes and test cases; external claims must carry sources;
- Community norms are in [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md): disagreement, objection, and evidence are welcome; unsourced information is not.

## License

[Apache License 2.0](LICENSE)

## Skill Packaging

The repository root includes a `SKILL.md` (Agent Skills format): name/description front matter plus usage and output notes, ready to plug into skill-capable agents.
