# 白泽 · 可查证的知识入口

[中文](README.md) | English

> 白泽，通晓万物之名，见则识之。
> 输入一个问题，得到带证据链的答案：每个结论标注原始来源和适用条件，
> 同一问题的不同观点并排呈现，分歧点一目了然。

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
[![Evolution Kernel](https://github.com/tanbopiao/baize-entry/actions/workflows/evolution.yml/badge.svg)](https://github.com/tanbopiao/baize-entry/actions/workflows/evolution.yml)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-11%2F11%20passing-brightgreen.svg)](tests/)
[![Deps](https://img.shields.io/badge/dependencies-zero-success.svg)](#设计原则)

*元极恒一出品。*

本仓库由[自动进化内核](docs/evolution/LEDGER.md)守护：每小时公开面巡检与健康体检，进化台账实时追加、全程可查。

## 为什么需要白泽

AI 回答知识问题时最大的痛点不是「答不出」，而是「说得像真的但查无出处」：
来源缺失、把有条件的结论说成绝对正确、把少数观点包装成共识。
用户无从判断该信多少，只能自己再搜一遍。

白泽把「可查证」做成产品内核：

- **证据链答案**：每个结论后附原始来源链接、发布时间和适用条件，点开即可核对原文；
- **分歧并排**：同一问题的不同观点（含少数派）分区呈现，标注各方依据和共识程度，不做悄悄折中；
- **可信度标注**：区分「多来源一致」「单一来源」「存在争议」，不把不确定说成确定；
- **追问留痕**：连续追问时记住已核验的事实，不重复检索、不前后矛盾。

## 白泽不是什么

| | 普通搜索 / 问答 | 典型 RAG 问答 | 白泽 |
|---|---|---|---|
| 给出结论 | 一堆链接，自己判断 | 一段流畅的答案 | 一组并排的观点 |
| 来源 | 要自己点开核对 | 常被省略或混入正文 | 逐条挂接，点开即核 |
| 分歧 | 淹没在排序里 | 被折中成「一方面…另一方面」 | 原样并排，不调和 |
| 不确定的事 | 看不出来 | 说得像确定的 | 明确标「存在争议」 |
| 追问 | 从头再搜 | 可能前后矛盾 | 沿用已核验事实并标注 |

一句话：白泽不替你下结论，它把「谁在什么条件下、什么时候、说过什么」摆清楚，判断权还给你。

## 真实输出长什么样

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

注意三件事：两派观点都在场且各挂各的来源；「适量」「过量」这些适用条件跟着结论走；
整题标注 `disputed`——不把有争议的事说成定论。

## 快速开始

```bash
git clone https://github.com/tanbopiao/baize-entry.git
cd baize-entry
python -m unittest discover -s tests -v   # 自测
python examples/demo.py                    # 演示
```

零第三方依赖（Python 3.8+ 纯标准库）。


## Agent 一键接入

给智能体/Agent 用的最短路径：

```bash
# 1. 安装
pip install baize-entry

# 2. 验证（从源码克隆本仓后）
# 见 README 快速开始
```

完整自装手册（环境确认 → 安装 → 接入方式 → 验证 → 常见问题）见 **[docs/agent-setup.md](docs/agent-setup.md)**；何时用哪个组件见根目录 `SKILL.md`。
## 一分钟上手

```python
from baize.pipeline import BaizeEngine
from baize.retrieve import LocalCorpusAdapter

# 检索能力由适配器注入：本地语料、网络搜索、知识库均可
engine = BaizeEngine(adapters=[LocalCorpusAdapter(my_corpus)])

answer = engine.answer("喝咖啡对健康有影响吗")
print(answer.consensus)   # disputed —— 存在争议
for vp in answer.viewpoints:
    print(vp.camp, vp.credibility, vp.claim_text)
    for e in vp.evidences:
        print("   ↳", e.source_name, e.publish_time, e.source_url)
```

## 试试这些问题

以下问题都有真实分歧，适合作为接入真实检索后的验收基准：

1. 喝咖啡对健康有影响吗（分歧并排 + 存在争议）
2. 儿童发烧要不要马上吃退烧药（适用条件标注）
3. 味精真的有害健康吗（多来源一致 vs 少数派不抹掉）
4. 每天喝八杯水才健康吗（流行说法查出处）
5. 阿司匹林能不能预防心脏病（全链路综合演示）

架构逻辑详见 [ARCHITECTURE.md](ARCHITECTURE.md)，路线图见 [docs/ROADMAP.md](docs/ROADMAP.md)。

## 真实检索

引擎不绑定任何检索服务，仓库自带三路真实适配器（纯标准库实现）：

- **Crossref**：期刊文献题目、摘要与 DOI 链接（公开 API，无需凭据）；
- **arXiv**：预印本题目、摘要与原文链接（公开 API，无需凭据）；
- **智谱网页搜索**：通用网页搜索路（可选，需凭据——见下节）。

命令行直接查证一个问题：

```bash
python -m baize "Does coffee consumption affect health outcomes"
python -m baize "问题" --json          # 结构化输出
python -m baize "问题" --rows 8        # 每路取 8 条
```

也可以作为库使用：

```python
from baize.pipeline import BaizeEngine
from baize.adapters import CrossrefAdapter, ArxivAdapter

engine = BaizeEngine(adapters=[CrossrefAdapter(), ArxivAdapter()])
answer = engine.answer("Does coffee consumption affect health outcomes")
```

网络失败时该路降级为空结果，其余路照常，整轮回答不中断。

### 接入你自己的网页搜索路（凭据注入）

仓库另带一路智谱开放平台 Web Search 适配器（`ZhipuWebSearchAdapter`），
把通用网页结果接入证据链。遵循「引擎不持凭据」原则：
密钥由使用方在运行时注入（构造参数或环境变量），不落盘、不入仓；
未配置凭据或调用失败时该路自动降级跳过，其余路照常。

```bash
export BAIZE_ZHIPU_API_KEY="你的钥匙"    # 使用方自行注入，勿提交仓库
```

```python
from baize.pipeline import BaizeEngine
from baize.adapters import CrossrefAdapter, ArxivAdapter, ZhipuWebSearchAdapter

engine = BaizeEngine(adapters=[
    CrossrefAdapter(), ArxivAdapter(),
    ZhipuWebSearchAdapter(),          # 自动读取 BAIZE_ZHIPU_API_KEY
])
answer = engine.answer("喝咖啡对健康有影响吗")
```

说明：智谱网页搜索为按次计费的开放平台服务（`search_std` 约 0.01 元/次），
由使用方自行承担；查询超 70 字符自动截断（API 上限）；
任何其他开放平台搜索 API 也可按同样方式实现 `SourceAdapter` 子类接入。
共识程度分四档：`consensus`（多来源一致）/ `disputed`（存在分歧）/
`tentative`（证据单薄，待核证）/ `insufficient`（证据不足）——
全部单一来源时绝不虚称共识。

## 无人值守演示

参考「班次自动运行」的形态，仓库自带一个无人值守运行器：

```bash
python examples/unattended_runner.py            # 跑一轮，写记录
python examples/unattended_runner.py --keep 20  # 保留最近 20 轮
python examples/unattended_runner.py --live     # 实况模式：真实检索
```

每轮自动跑完五题全链路加自测，把带时间戳的运行记录追加到
`demo/demo_data.json`（保留最近 20 轮），全程无人工操作。
配套的[演示实况页](https://huodouai.com/whitepaper/baize-demo-20261203.html)
读取该文件渲染：累计轮次脉搏、最新一轮五题的分歧并排与证据链、运行台账。

默认演示模式（内置示例语料，证据来自 example.org 示例条目）；
加 `--live` 切到实况模式，走 Crossref + arXiv 真实检索，运行器无需其他改动。

## 设计原则

1. **引擎不持凭据**：检索能力通过 `SourceAdapter` 适配器注入，接入什么服务由使用方决定；
2. **纯标准库**：核心算子零第三方依赖，方便审计与嵌入；
3. **只排序不折中**：分歧呈现保留各方原话与依据，不输出调和性结论；
4. **留痕要标注**：沿用已核验结论时明确标记 `reused`，不把旧答案伪装成新检索；
5. **不确定就说不确定**：证据不足时返回 `insufficient`，绝不硬凑一个答案。

## Mascot · 白泽

Baize now has its own mascot — the little guardian beast from the *Classic of Mountains and Seas* who "knows all things and keeps watch over every being". The design baseline is locked in [`docs/mascot/`](docs/mascot/): the character sheet (`baize-mascot-sheet.png`) and the standing portrait (`baize-mascot.png`). Future artwork must be derived from these locked baselines (image-to-image only), so the little beast stays recognizable wherever it shows up. A first sticker set (12 poses, led by the "Check the Source" sticker below) is also locked as the sticker-layer baseline.

白泽有了自己的神兽萌宠形象——《山海经》里「通晓万物、护佑众生」的小守护兽。形象基准已锁档于 [`docs/mascot/`](docs/mascot/)：形象设定集（`baize-mascot-sheet.png`）与单体立绘（`baize-mascot.png`）；后续衍生图一律以基准图图生图，保持形象一致。表情包第一辑（12 张，以「查有出处」领衔）也已锁档为表情包层基准。

<p align="center">
  <img src="docs/mascot/baize-mascot.png" width="360" alt="Baize mascot / 白泽神兽萌宠">
</p>

<p align="center">
  <img src="docs/mascot/baize-sticker-chayouchuzu.png" width="180" alt="Baize sticker: Check the Source / 白泽表情包：查有出处">
</p>

## 社区与贡献

- 发现安全问题请看 [SECURITY.md](SECURITY.md)；
- 想参与共建请看 [CONTRIBUTING.md](CONTRIBUTING.md)——新算子须附边界说明与用例，引用外部结论必须附来源；
- 社区约定见 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)：欢迎分歧、反对与证据，不传播无来源信息。

## 许可证

[Apache License 2.0](LICENSE)

## Skill 封装

仓库根目录带 `SKILL.md`（Agent Skills 格式）：name/description 前言＋用法与输出说明，可直接挂入支持技能的智能体。

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope 作品页</a></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is baize-entry?**
白泽 · 可查证的知识入口 (baize-entry) — 本仓库由[自动进化内核](docs/evolution/LEDGER.md)守护：每小时公开面巡检与健康体检，进化台账实时追加、全程可查。. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.
