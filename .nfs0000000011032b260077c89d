# 白泽 · 可查证的知识入口

> 白泽，通晓万物之名，见则识之。
> 输入一个问题，得到带证据链的答案：每个结论标注原始来源和适用条件，
> 同一问题的不同观点并排呈现，分歧点一目了然。

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)](tests/)

## 为什么需要白泽

AI 回答知识问题时最大的痛点不是「答不出」，而是「说得像真的但查无出处」：
来源缺失、把有条件的结论说成绝对正确、把少数观点包装成共识。
用户无从判断该信多少，只能自己再搜一遍。

白泽把「可查证」做成产品内核：

- **证据链答案**：每个结论后附原始来源链接、发布时间和适用条件，点开即可核对原文；
- **分歧并排**：同一问题的不同观点（含少数派）分区呈现，标注各方依据和共识程度，不做悄悄折中；
- **可信度标注**：区分「多来源一致」「单一来源」「存在争议」，不把不确定说成确定；
- **追问留痕**：连续追问时记住已核验的事实，不重复检索、不前后矛盾。

## 快速开始

```bash
git clone https://github.com/tanbopiao/baize-entry.git
cd baize-entry
python -m unittest discover -s tests -v   # 自测
python examples/demo.py                    # 演示
```

零第三方依赖（Python 3.8+ 纯标准库）。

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

架构逻辑详见 [ARCHITECTURE.md](ARCHITECTURE.md)，路线图见 [docs/ROADMAP.md](docs/ROADMAP.md)。

## 设计原则

1. **引擎不持凭据**：检索能力通过 `SourceAdapter` 适配器注入，接入什么服务由使用方决定；
2. **纯标准库**：核心算子零第三方依赖，方便审计与嵌入；
3. **只排序不折中**：分歧呈现保留各方原话与依据，不输出调和性结论；
4. **留痕要标注**：沿用已核验结论时明确标记 `reused`，不把旧答案伪装成新检索。

## 许可证

[Apache License 2.0](LICENSE)
