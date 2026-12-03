"""白泽 · 演示问题集内置语料（演示模式）。

五题各配 2~4 条示例证据，来源统一为 example.org 占位域名，
仅用于无人值守演示的本地语料模式；开题后接入真实检索适配器，
本语料退居降级备路。所有条目均为演示数据，不代表真实世界结论。
"""

DEMO_QUESTIONS = [
    "喝咖啡对健康有影响吗",
    "儿童发烧要不要马上吃退烧药",
    "味精真的有害健康吗",
    "每天喝八杯水才健康吗",
    "阿司匹林能不能预防心脏病",
]

DEMO_CORPUS = [
    # ── 题一：咖啡与健康（真实分歧）──
    {"source_url": "https://example.org/coffee-a", "source_name": "示例研究A",
     "publish_time": "2025-06-01", "claim_text": "适量饮用咖啡与较低心血管疾病风险相关",
     "quote": "每日1-2杯咖啡人群心血管风险更低", "conditions": "适量（每日1-2杯）", "stance": "support"},
    {"source_url": "https://example.org/coffee-b", "source_name": "示例研究B",
     "publish_time": "2025-08-15", "claim_text": "适量饮用咖啡与较低心血管疾病风险相关",
     "quote": "咖啡摄入与心血管获益存在关联", "conditions": "适量饮用", "stance": "support"},
    {"source_url": "https://example.org/coffee-c", "source_name": "示例研究C",
     "publish_time": "2025-09-20", "claim_text": "过量咖啡因摄入与焦虑和睡眠障碍相关",
     "quote": "高剂量咖啡因组焦虑评分升高", "conditions": "过量摄入", "stance": "against"},
    # ── 题二：儿童退烧（适用条件标注）──
    {"source_url": "https://example.org/fever-a", "source_name": "示例指南A",
     "publish_time": "2025-03-10", "claim_text": "儿童发烧超过38.5度或明显不适时可使用退烧药",
     "quote": "腋温≥38.5℃或明显不适时建议药物退热", "conditions": "腋温≥38.5℃或明显不适", "stance": "support"},
    {"source_url": "https://example.org/fever-b", "source_name": "示例指南B",
     "publish_time": "2025-05-02", "claim_text": "儿童发烧超过38.5度或明显不适时可使用退烧药",
     "quote": "退热处理以改善舒适度为目标", "conditions": "以舒适度为目标", "stance": "support"},
    {"source_url": "https://example.org/fever-c", "source_name": "示例科普C",
     "publish_time": "2024-11-08", "claim_text": "儿童发烧必须立刻用药物压下去否则会烧坏脑子",
     "quote": "发烧不退烧会烧坏脑子", "conditions": "", "stance": "against"},
    # ── 题三：味精（共识 vs 少数派）──
    {"source_url": "https://example.org/msg-a", "source_name": "示例机构A",
     "publish_time": "2025-01-15", "claim_text": "正常食用量味精对健康人群是安全的",
     "quote": "谷氨酸钠在正常膳食摄入水平下安全性良好", "conditions": "正常食用量", "stance": "support"},
    {"source_url": "https://example.org/msg-b", "source_name": "示例机构B",
     "publish_time": "2025-04-22", "claim_text": "正常食用量味精对健康人群是安全的",
     "quote": "未见正常摄入与不良健康结局的因果关联", "conditions": "健康人群", "stance": "support"},
    {"source_url": "https://example.org/msg-c", "source_name": "示例旧闻C",
     "publish_time": "2019-08-30", "claim_text": "味精加热会产生有害物质导致中毒",
     "quote": "味精加热后有毒", "conditions": "", "stance": "against"},
    # ── 题四：八杯水（流行说法查出处）──
    {"source_url": "https://example.org/water-a", "source_name": "示例营养A",
     "publish_time": "2025-02-18", "claim_text": "每日饮水量应按体重活动量与饮食个体化确定",
     "quote": "水需要量因体重、活动水平与膳食而异", "conditions": "个体化", "stance": "support"},
    {"source_url": "https://example.org/water-b", "source_name": "示例营养B",
     "publish_time": "2025-07-11", "claim_text": "每日饮水量应按体重活动量与饮食个体化确定",
     "quote": "无统一饮水量标准，口渴即饮", "conditions": "个体化", "stance": "support"},
    {"source_url": "https://example.org/water-c", "source_name": "示例流传C",
     "publish_time": "unknown", "claim_text": "每天必须喝满八杯水才能满足代谢需要",
     "quote": "每天8杯水", "conditions": "", "stance": "against"},
    # ── 题五：阿司匹林（全链路综合）──
    {"source_url": "https://example.org/asa-a", "source_name": "示例研究A",
     "publish_time": "2025-05-30", "claim_text": "特定高危人群服用阿司匹林可降低心血管事件风险",
     "quote": "高危人群一级预防获益存在", "conditions": "特定高危人群（遵医嘱）", "stance": "support"},
    {"source_url": "https://example.org/asa-b", "source_name": "示例研究B",
     "publish_time": "2025-09-12", "claim_text": "特定高危人群服用阿司匹林可降低心血管事件风险",
     "quote": "既往指南推荐高危人群使用", "conditions": "遵医嘱", "stance": "support"},
    {"source_url": "https://example.org/asa-c", "source_name": "示例研究C",
     "publish_time": "2025-10-05", "claim_text": "健康人群常规服用阿司匹林出血风险超过获益",
     "quote": "常规一级预防出血风险上升", "conditions": "健康人群常规服用", "stance": "against"},
]
