#!/usr/bin/env python3
"""轻量级中文成稿 AI 线索扫描器（仅作提醒，不自动改文，无外部依赖）。"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Hit:
    line: int
    category: str
    match: str


RULES: list[tuple[str, re.Pattern[str]]] = [
    (
        "§1 翻案腔/变形",
        re.compile(
            r"不仅(?:仅)?是[^，。！？\n]{1,24}[，、；]?(?:更是|而是)"
            r"|不是[^，。！？\n]{1,20}[，、；]?而是"
            r"|并非[^，。！？\n]{1,20}[，、；]?而是"
            r"|与其说[^，。！？\n]{1,20}[，、；]?(?:不如说|倒不如|毋宁说)"
            r"|表面上?[^，。！？\n]{1,16}[，、；]?实际上?"
            r"|看似[^，。！？\n]{1,16}[，、；]?实则"
            r"|你以为[^，。！？\n]{1,20}[，、；]?其实"
            r"|[^，。！？“”「」\"\s]{1,10}不重要[，,]重要的是"
        ),
    ),
    (
        "§4/§5/§32 套路开场或收尾",
        re.compile(
            r"在当今[^，。！？\n]{0,16}(?:时代|社会|世界)"
            r"|随着[^，。！？\n]{1,16}的不断发展"
            r"|众所周知|让我们深入了解|话不多说"
            r"|大多数人忽略的|没人告诉你的是"
            r"|让我们[^，。！？\n]{1,16}吧"
            r"|而这[，,]?(?:只是|才是)[^，。！？\n]{1,16}的开始"
        ),
    ),
    (
        "§17 高频词/商业黑话",
        re.compile(
            r"赋能|抓手|底层逻辑|顶层设计|认知跃迁|拉通|全链路|组合拳|打开想象空间|技术底座"
            r"|颗粒度|生态位|价值闭环|商业闭环|迭代闭环"
            r"|蓬勃发展|方兴未艾|日新月异|应运而生|独具匠心|里程碑式?"
            r"|值得注意的是|综上所述|总而言之"
        ),
    ),
    (
        "§17 AI 伪文艺词",
        re.compile(r"安放|抵达|微光|褶皱|丰盈|滚烫|轻盈|赤裸|剥开"),
    ),
    (
        "§27 聊天残渣",
        re.compile(
            r"希望这对您有帮助|这是一个很好的问题|您说得完全对|您提到的很关键"
            r"|如果您想让我[^，。！？\n]{0,16}请告诉我"
        ),
    ),
    (
        "反假活人感",
        re.compile(r"老铁|兄弟们|咱就是说|泡杯茶慢慢说"),
    ),
]

INLINE_CODE_RE = re.compile(r"`[^`]*`")
MD_LINK_URL_RE = re.compile(r"\]\([^)]*\)")
DIRECT_QUOTE_RE = re.compile(r"“[^”\n]*”|「[^」\n]*」|\"[^\"\n]*\"")
TABLE_SEP_RE = re.compile(r"^\s*\|?(?:\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?\s*$")


def strip_ignored_spans(line: str) -> str:
    """移除行内代码、链接 URL 和直接引语，避免误报。"""
    cleaned = INLINE_CODE_RE.sub("", line)
    cleaned = MD_LINK_URL_RE.sub("]", cleaned)
    cleaned = DIRECT_QUOTE_RE.sub("", cleaned)
    return cleaned


def iter_prose_lines(text: str) -> list[tuple[int, str]]:
    """跳过 YAML frontmatter、围栏代码块与表格分隔行。"""
    lines = text.splitlines()
    result: list[tuple[int, str]] = []
    in_fence = False
    fence_marker = ""
    idx = 0

    if lines and lines[0].strip() == "---":
        idx = 1
        while idx < len(lines) and lines[idx].strip() != "---":
            idx += 1
        idx += 1

    while idx < len(lines):
        raw = lines[idx]
        stripped = raw.strip()
        if not in_fence and (stripped.startswith("```") or stripped.startswith("~~~")):
            in_fence = True
            fence_marker = stripped[:3]
        elif in_fence and stripped.startswith(fence_marker):
            in_fence = False
        elif not in_fence and not TABLE_SEP_RE.match(raw):
            result.append((idx + 1, strip_ignored_spans(raw)))
        idx += 1
    return result


def scan_text(text: str) -> list[Hit]:
    hits: list[Hit] = []
    prose_lines = iter_prose_lines(text)
    dash_lines: list[int] = []

    for lineno, line in prose_lines:
        for category, pattern in RULES:
            for m in pattern.finditer(line):
                hits.append(Hit(lineno, category, m.group(0)))
        dash_count = line.count("——")
        if dash_count >= 2:
            hits.append(Hit(lineno, "§12 破折号密集", f"单行出现 {dash_count} 次「——」"))
        if dash_count > 0:
            dash_lines.extend([lineno] * dash_count)

    # 单次有目的的破折号不提醒；全文累计 >= 3 次才作弱信号提醒
    if len(dash_lines) >= 3:
        hits.append(
            Hit(dash_lines[0], "§12 破折号较多（弱信号）", f"全文共出现 {len(dash_lines)} 次「——」")
        )

    return sorted(hits, key=lambda h: (h.line, h.category))


def run_self_test() -> None:
    sample = """---
title: 赋能测试
---
在当今这个瞬息万变的时代，这不仅仅是一次升级，更是底层逻辑的跃迁。
老铁，泡杯茶慢慢说，让时间安放微光。
这里有一个破折号——接着第二个破折号——用来连分句。
我本来打算答应——直到看见押金金额。温度 20–25 °C，见 pp. 12–18。
他说：“赋能与抓手不是重点，而是表象。”
她写着："你以为很稳，其实早塌了。"
行内代码 `赋能` 和链接 [说明](https://example.com/赋能) 不应触发。
```
在当今这个时代，赋能全链路，不是 A 而是 B。
```
"""
    hits = scan_text(sample)
    categories = {h.category for h in hits}
    assert "§1 翻案腔/变形" in categories, f"未抓到翻案腔：{hits}"
    assert "§4/§5/§32 套路开场或收尾" in categories, f"未抓到套路开场：{hits}"
    assert "§17 高频词/商业黑话" in categories, f"未抓到商业黑话：{hits}"
    assert "§17 AI 伪文艺词" in categories, f"未抓到伪文艺词：{hits}"
    assert "反假活人感" in categories, f"未抓到假活人感：{hits}"
    assert "§12 破折号密集" in categories, f"未抓到密集破折号：{hits}"
    # 验证跳过区域（frontmatter 第 2 行、直接引语第 8/9 行、行内代码第 10 行、代码块第 12 行）均未误报
    hit_lines = {h.line for h in hits}
    for ignored in (2, 8, 9, 10, 12):
        assert ignored not in hit_lines, f"误报了应忽略的第 {ignored} 行：{hits}"
    # 单次破折号和数值范围不应触发提醒
    clean = "我本来打算答应——直到看见押金金额。实验温度控制在 20–25 °C。"
    assert scan_text(clean) == [], f"误报了正常文本：{scan_text(clean)}"
    print("check-prose.py 自检全部通过")


def main() -> int:
    parser = argparse.ArgumentParser(description="扫描中文成稿中的常见 AI 写作线索（仅作提醒）。")
    parser.add_argument("paths", nargs="*", help="待扫描文件路径；传 - 表示从标准输入读取")
    parser.add_argument("--fail-on-hits", action="store_true", help="命中线索时返回退出码 1")
    parser.add_argument("--self-test", action="store_true", help="运行内置自检用例")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return 0
    if not args.paths:
        parser.print_help()
        return 0

    total_hits = 0
    for raw_path in args.paths:
        if raw_path == "-":
            label, content = "<stdin>", sys.stdin.read()
        else:
            path = Path(raw_path)
            if not path.is_file():
                print(f"跳过不存在的文件：{raw_path}", file=sys.stderr)
                continue
            label, content = str(path), path.read_text(encoding="utf-8")

        hits = scan_text(content)
        total_hits += len(hits)
        print(f"=== {label}（命中 {len(hits)} 条线索）===")
        for h in hits:
            print(f"  L{h.line:<4} [{h.category}] {h.match}")

    if total_hits:
        print("提示：以上仅作检查线索，需结合上下文与体裁语域判断，命中本身不构成修改理由。")
    return 1 if (args.fail_on_hits and total_hits > 0) else 0


if __name__ == "__main__":
    raise SystemExit(main())
