#!/usr/bin/env python
"""白泽仓库自动进化内核（零凭据、零外部依赖）。

设计口径（对齐仓库生长规范）：
- 冲刺期（作品提交窗口 2026-12-05 10:00 ~ 2026-12-07 10:00 +08:00，含其前）
  只做公开面洁净巡检：内部路径 / 内部用语 / 凭据线索，发现即报不擅改；
- 冲刺结束后进入常态：洁净巡检 + 健康度体检（版本一致、CI 状态、README 引用完整），
  提案只入账开票（未裁提案），不自动改代码；
- 全绿静默：无发现时不写账、不开票、不提交。

输出：stdout 打印 JSON 摘要；有发现时追加 docs/evolution/LEDGER.md 并把
摘要写到 EVOLUTION_SUMMARY 环境变量指定的路径（供工作流开票）。
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LEDGER = REPO / "docs" / "evolution" / "LEDGER.md"
CST = timezone(timedelta(hours=8))

# 冲刺期：作品提交窗口。窗口结束前一律巡检模式（保守侧）。
SPRINT_END = datetime(2026, 12, 7, 10, 0, 0, tzinfo=CST)

# 明确不得出现在公开面的内部用语 / 路径 / 凭据线索。
# 元极恒一 / huodouai.com 为刻意公开的品牌信息，不在列。
INTERNAL_PATTERNS = [
    ("internal_term", r"ZONGYUAN|zongyuan|璇玑|xuanji|元神|零一二合|昆仑五仓"),
    ("internal_path", r"/root/workspace|/root/\.secrets|/root/system-skills"),
    ("phone_number", r"1[3-9]\d{9}"),
    ("credential", r"sk-[A-Za-z0-9]{8,}|BEGIN (RSA )?PRIVATE KEY|ghp_[A-Za-z0-9]{20,}"),
    ("credential_assign", r"""api[_-]?key\s*=\s*["'][A-Za-z0-9]{8,}["']"""),
    ("internal_host", r"\b(?:10|192\.168)\.\d+\.\d+\b|localhost:\d+"),
]

# 常态模式体检项
SKIP_DIRS = {".git", ".venv", "__pycache__", "node_modules", ".pytest_cache", "demo"}
TEXT_SUFFIXES = {
    ".py", ".md", ".toml", ".cfg", ".ini", ".yml", ".yaml", ".json", ".txt",
    ".html", ".js", ".css", ".sh", ".rst",
}


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=REPO, capture_output=True, text=True
    ).stdout.strip()


def scan_cleanliness() -> list[dict]:
    findings: list[dict] = []
    for path in REPO.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(REPO)
        if path == Path(__file__).resolve():
            continue  # 内核自身包含模式定义，不参与自扫
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if path.suffix not in TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for kind, pattern in INTERNAL_PATTERNS:
                if re.search(pattern, line):
                    findings.append(
                        {
                            "kind": kind,
                            "file": str(rel),
                            "line": lineno,
                            "excerpt": line.strip()[:120],
                        }
                    )
    return findings


def check_version_consistency() -> dict:
    """pyproject 版本应与最新 git 标签一致（常态模式）。"""
    try:
        pyproject = (REPO / "pyproject.toml").read_text(encoding="utf-8")
        match = re.search(r'version\s*=\s*"([^"]+)"', pyproject)
        repo_version = match.group(1) if match else "unknown"
        tags = git("tag", "--sort=-creatordate").splitlines()
        latest_tag = tags[0].lstrip("v") if tags and tags[0] else "none"
        ok = repo_version == latest_tag
        return {"check": "version_consistency", "ok": ok,
                "detail": f"pyproject={repo_version} latest_tag={latest_tag}"}
    except Exception as exc:  # noqa: BLE001
        return {"check": "version_consistency", "ok": False, "detail": f"error: {exc}"}


def check_readme_references() -> dict:
    """README 中引用的相对路径文件应存在（常态模式）。"""
    readme = REPO / "README.md"
    missing = []
    if readme.exists():
        for ref in re.findall(r"\(([\w./-]+\.(?:py|md|json))\)", readme.read_text(encoding="utf-8")):
            if ref.startswith("http"):
                continue
            if not (REPO / ref).exists():
                missing.append(ref)
    return {"check": "readme_references", "ok": not missing, "detail": f"missing={missing}"}


def main() -> int:
    now = datetime.now(CST)
    mode = "patrol" if now < SPRINT_END else "normal"
    findings = scan_cleanliness()
    checks: list[dict] = []
    if mode == "normal":
        checks.append(check_version_consistency())
        checks.append(check_readme_references())

    failed_checks = [c for c in checks if not c["ok"]]
    summary = {
        "time": now.isoformat(),
        "mode": mode,
        "findings": findings,
        "checks": checks,
        "all_green": not findings and not failed_checks,
    }

    if summary["all_green"]:
        # 每日心跳：CST 09:43 班次即使全绿也写一条心跳，让进化记录对外可见。
        if now.hour == 9:
            LEDGER.parent.mkdir(parents=True, exist_ok=True)
            if not LEDGER.exists():
                LEDGER.write_text(
                    "# 白泽进化台账\n\n内核每小时自动巡检，本文件为追加式进化记录。\n",
                    encoding="utf-8",
                )
            with LEDGER.open("a", encoding="utf-8") as fh:
                fh.write(f"\n## {now.date()} 心跳\n\n- 巡检全绿，公开面洁净，无待拍板事项。\n")
        print(json.dumps(summary, ensure_ascii=False))
        return 0

    # 有发现：入账（追加式台账）
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"\n## {now.isoformat()}（{mode}）\n"]
    for f in findings:
        lines.append(f"- [发现][{f['kind']}] `{f['file']}:{f['line']}` — {f['excerpt']}")
    for c in failed_checks:
        lines.append(f"- [体检未过][{c['check']}] {c['detail']}")
    lines.append("- 处置：发现即报不擅改，待拍板。\n")
    with LEDGER.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines))

    out_path = os.environ.get("EVOLUTION_SUMMARY", "")
    if out_path:
        Path(out_path).write_text(
            json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
