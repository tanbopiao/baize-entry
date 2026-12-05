"""白泽 · 真实检索适配器。

接入公开学术检索源，让引擎拿到真实世界的证据：
- CrossrefAdapter：Crossref 文献元数据（期刊论文题目、摘要、DOI 链接）；
- ArxivAdapter：arXiv 预印本（题目、摘要、原文链接）。

设计约束与引擎一致：纯标准库（urllib + json + xml.etree），
不持有任何凭据；两个源都是公开 API，无需注册。
网络失败时静默降级为空结果并记录 last_error，不中断整轮回答。

边界：适配器只取回证据，不判断可信度、不标注立场——
真实检索拿到的证据一律 stance="neutral"，阵营由分歧并排算子
按来源结构判定（见 dissent.py 的中立回退规则）。
"""
import json
import os
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any, Dict, List

from .models import Evidence
from .retrieve import SourceAdapter

_DEFAULT_TIMEOUT = 15
_ABSTRACT_MAX = 200


def _http_get_json(url: str, timeout: int) -> Dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "baize-entry/0.2 (verifiable knowledge entry)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _http_get_text(url: str, timeout: int) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "baize-entry/0.2 (verifiable knowledge entry)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8")


def _strip_jats(text: str) -> str:
    """去掉摘要里的 JATS/HTML 标签，压平空白。"""
    no_tags = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", no_tags).strip()


def _clip(text: str, limit: int = _ABSTRACT_MAX) -> str:
    text = text or ""
    return text if len(text) <= limit else text[: limit - 1] + "…"


def parse_crossref_item(item: Dict[str, Any]) -> Evidence:
    """把 Crossref works 单条结果转成证据（独立函数，便于离线测试）。"""
    doi = item.get("DOI", "")
    url = item.get("URL") or ("https://doi.org/" + doi if doi else "")
    title = _strip_jats(" ".join(item.get("title") or []))
    journal = _strip_jats(" ".join(item.get("container-title") or [])) or "Crossref"
    date_parts = (item.get("issued") or {}).get("date-parts") or [[None]]
    year = date_parts[0][0] if date_parts and date_parts[0] else None
    abstract = _clip(_strip_jats(item.get("abstract", "")))
    return Evidence(
        source_url=url,
        source_name=journal,
        publish_time=str(year) if year else "unknown",
        claim_text=title,
        quote=abstract,
        stance="neutral",
        adapter="crossref",
    )


class CrossrefAdapter(SourceAdapter):
    """Crossref 公开 API 适配器：学术文献题目与摘要。

    polite pool：可选传 mailto（联系邮箱），Crossref 对带邮箱的
    请求走更快的通道；不传也能用。
    """

    name = "crossref"

    def __init__(self, max_results: int = 5, timeout: int = _DEFAULT_TIMEOUT, mailto: str = ""):
        self.max_results = max_results
        self.timeout = timeout
        self.mailto = mailto
        self.last_error = ""

    def search(self, query: str) -> List[Evidence]:
        params = {"query": query, "rows": str(self.max_results)}
        if self.mailto:
            params["mailto"] = self.mailto
        url = "https://api.crossref.org/works?" + urllib.parse.urlencode(params)
        try:
            data = _http_get_json(url, self.timeout)
            items = (data.get("message") or {}).get("items") or []
            self.last_error = ""
            return [parse_crossref_item(it) for it in items if it.get("title")]
        except Exception as exc:  # 网络失败降级为空，不中断整轮
            self.last_error = f"{type(exc).__name__}: {exc}"
            return []


def parse_arxiv_entry(entry: ET.Element, ns: Dict[str, str]) -> Evidence:
    """把 arXiv Atom 单条 entry 转成证据（独立函数，便于离线测试）。"""
    def _text(path: str) -> str:
        node = entry.find(path, ns)
        return re.sub(r"\s+", " ", (node.text or "")).strip() if node is not None else ""

    entry_id = _text("atom:id")
    published = _text("atom:published")
    return Evidence(
        source_url=entry_id,
        source_name="arXiv",
        publish_time=published[:10] if published else "unknown",
        claim_text=_text("atom:title"),
        quote=_clip(_text("atom:summary")),
        stance="neutral",
        adapter="arxiv",
    )


class ArxivAdapter(SourceAdapter):
    """arXiv 公开 API 适配器：预印本题目与摘要。"""

    name = "arxiv"
    _NS = {"atom": "http://www.w3.org/2005/Atom"}

    def __init__(self, max_results: int = 5, timeout: int = _DEFAULT_TIMEOUT):
        self.max_results = max_results
        self.timeout = timeout
        self.last_error = ""

    def search(self, query: str) -> List[Evidence]:
        url = (
            "https://export.arxiv.org/api/query?"
            + urllib.parse.urlencode({"search_query": f"all:{query}", "max_results": self.max_results})
        )
        try:
            root = ET.fromstring(_http_get_text(url, self.timeout))
            entries = root.findall("atom:entry", self._NS)
            self.last_error = ""
            return [parse_arxiv_entry(e, self._NS) for e in entries if e.find("atom:title", self._NS) is not None]
        except Exception as exc:
            self.last_error = f"{type(exc).__name__}: {exc}"
            return []

def _http_post_json(url: str, payload: Dict[str, Any], api_key: str, timeout: int) -> Dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "User-Agent": "baize-entry/0.2 (verifiable knowledge entry)",
            "Content-Type": "application/json",
            "Authorization": "Bearer " + api_key,
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def parse_zhipu_result(item: Dict[str, Any]) -> Evidence:
    """把智谱 web_search 单条结果转成证据（独立函数，便于离线测试）。"""
    return Evidence(
        source_url=item.get("link", "") or item.get("url", ""),
        source_name=item.get("media", "") or "智谱搜索",
        publish_time=item.get("publish_date", "") or "unknown",
        claim_text=_strip_jats(item.get("title", "")),
        quote=_clip(_strip_jats(item.get("content", ""))),
        stance="neutral",
        adapter="zhipu-web",
    )


class ZhipuWebSearchAdapter(SourceAdapter):
    """智谱开放平台 Web Search API 适配器：通用网页搜索证据路。

    凭据由使用方注入（构造参数 api_key 或环境变量 BAIZE_ZHIPU_API_KEY），
    适配器不落盘、不入仓；引擎与仓库均不持有任何密钥。
    查询超 70 字符自动截断（API 上限）；未配置凭据或网络失败时
    降级为空结果并记录 last_error，不中断整轮回答。
    """

    name = "zhipu-web"
    _ENDPOINT = "https://open.bigmodel.cn/api/paas/v4/web_search"
    _QUERY_MAX = 70  # 官方限制：search_query 建议不超过 70 字符

    def __init__(self, api_key: str = "", max_results: int = 5,
                 timeout: int = _DEFAULT_TIMEOUT,
                 search_engine: str = "search_std", recency: str = "noLimit"):
        self.api_key = api_key or os.environ.get("BAIZE_ZHIPU_API_KEY", "")
        self.max_results = max(1, min(int(max_results), 50))
        self.timeout = timeout
        self.search_engine = search_engine
        self.recency = recency
        self.last_error = ""

    def search(self, query: str) -> List[Evidence]:
        if not self.api_key:
            self.last_error = "missing_credentials: 传入 api_key 或设置环境变量 BAIZE_ZHIPU_API_KEY"
            return []
        payload = {
            "search_query": query[: self._QUERY_MAX],
            "search_engine": self.search_engine,
            "search_intent": False,
            "count": self.max_results,
            "search_recency_filter": self.recency,
        }
        try:
            data = _http_post_json(self._ENDPOINT, payload, self.api_key, self.timeout)
            items = data.get("search_result") or []
            self.last_error = ""
            return [parse_zhipu_result(it) for it in items if it.get("title")]
        except Exception as exc:  # 网络失败降级为空，不中断整轮
            self.last_error = f"{type(exc).__name__}: {exc}"
            return []
