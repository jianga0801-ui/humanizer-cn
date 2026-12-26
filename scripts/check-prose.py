#!/usr/bin/env python3
"""中文成稿 AI 线索扫描、节奏格式体检与原稿/改稿防编造对账器（纯标准库，仅作提醒）。"""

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


# 1. 全量外置词库与句式规则（接管 SKILL.md 外置的扩展词表）
RULES: list[tuple[str, re.Pattern[str]]] = [
    (
        "§1 翻案腔/变形",
        re.compile(
            r"不仅(?:仅)?是[^，。！？\n]{1,24}[，、；]?(?:更是|而是)"
            r"|不是[^，。！？\n]{1,20}[，、；]?而是"
            r"|并非[^，。！？\n]{1,20}[，、；]?而是"
            r"|不在于[^，。！？\n]{1,20}[，、；]?而在于"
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
            r"|在这个[^，。！？\n]{1,16}的(?:时代|年代)"
            r"|随着[^，。！？\n]{1,16}的(?:不断)?发展"
            r"|众所周知|让我们深入了解|接下来我们看看|话不多说|先说结论"
            r"|大多数人忽略的|大家常搞错的是|没人告诉你的是|鲜为人知的是"
            r"|难的部分在于|真正值得分享的部分是"
            r"|让我们[^，。！？\n]{1,16}吧"
            r"|而这[，,]?(?:只是|才是)[^，。！？\n]{1,16}的开始"
            r"|剩下的[，,]?交给时间|未来一片光明|激动人心的时代即将到来"
        ),
    ),
    (
        "中文专属 四字格/充气势成语",
        re.compile(
            r"锦上添花|如火如荼|方兴未艾|日新月异|应运而生|独具匠心|精益求精|相得益彰"
            r"|缺一不可|蓬勃发展|精彩纷呈|叹为观止|如诗如画|风景如画|必游之地|不可磨灭"
            r"|至关重要|不可或缺|不可替代|跨越式"
        ),
    ),
    (
        "§17 高频套词/商业黑话",
        re.compile(
            r"赋能|抓手|商业闭环|价值闭环|迭代闭环|能力沉淀|底层逻辑|顶层设计|认知跃迁"
            r"|价值释放|能力建设|拉通|全链路|组合拳|打开想象空间|结构性机会|关键命题"
            r"|深层逻辑|技术底座|公共底座|颗粒度|生态位|心智|范式|打法|内容矩阵"
            r"|无缝|丝滑|致力于|匠心打造|打造极致体验|里程碑式?"
            r"|此外|与此同时|值得注意的是|需要指出的是|综上所述|总而言之|深入探讨"
            r"|彰显|凸显|印证"
        ),
    ),
    (
        "§17 AI 伪文艺词/抽象拟人",
        re.compile(
            r"安放|抵达|微光|褶皱|丰盈|滚烫|轻盈|赤裸|剥开"
            r"|时间保管|岁月打磨|岁月磨平|焦虑显出|孤独发芽"
        ),
    ),
    (
        "§17/中文专属 填充短语与名词化",
        re.compile(
            r"为了实现这一目标|由于[^，。！？\n]{1,14}的事实|在这个时间点|在您需要帮助的情况下"
            r"|具有[^，。！？\n]{1,10}的能力|具备[^，。！？\n]{1,10}的能力"
            r"|对[^，。！？\n]{1,12}进行(?:了)?[\u4e00-\u9fff]{2}|实现了[^，。！？\n]{1,12}的提升"
        ),
    ),
    (
        "§27 聊天残渣",
        re.compile(
            r"希望这对您有帮助|这是一个很好的问题|您说得完全对|您提到的很关键"
            r"|如果您想让我[^，。！？\n]{0,16}请告诉我|需要我为您[^，。！？\n]{0,12}吗"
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
SHORT_CONCEPT_QUOTE_RE = re.compile(r"“([\u4e00-\u9fffA-Za-z]{2,6})”|「([\u4e00-\u9fffA-Za-z]{2,6})」")
TABLE_SEP_RE = re.compile(r"^\s*\|?(?:\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?\s*$")
BOLD_LABEL_ITEM_RE = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+\*\*[^*\n]{1,20}[：:]\*\*|^\s*(?:[-*+]|\d+\.)\s+\*\*[^*\n]{1,20}\*\*[：:]")
LIST_OR_HEADING_PREFIX_RE = re.compile(r"^\s*(?:[-*+]|#+|\d+\.)\s+")
SENTENCE_SPLIT_RE = re.compile(r"[^。！？!?]+[。！？!?]")
SPEECH_LEAD_RE = re.compile(r"(?:说|道|问|答|写道|表示|指出|强调|坦言|回忆|感叹|警告|宣布)[：:，,]?\s*$")
NUMBER_TOKEN_RE = re.compile(r"(?<![A-Za-z0-9_])\d+(?:,\d{3})*(?:\.\d+)?%?(?![A-Za-z0-9_])")


def strip_code_and_urls(line: str) -> str:
    """仅移除行内代码与链接 URL，保留引号供引号体检和引语对账使用。"""
    cleaned = INLINE_CODE_RE.sub("", line)
    cleaned = MD_LINK_URL_RE.sub("]", cleaned)
    return cleaned


def strip_ignored_spans(line: str) -> str:
    """移除行内代码、链接 URL 和直接引语，避免在词表扫描中误报直接引语。"""
    return DIRECT_QUOTE_RE.sub("", strip_code_and_urls(line))


def iter_raw_prose_lines(text: str) -> list[tuple[int, str]]:
    """跳过 YAML frontmatter、围栏代码块与表格分隔行，返回 (行号, 去代码/URL后的散文行)。"""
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
            result.append((idx + 1, strip_code_and_urls(raw)))
        idx += 1
    return result


def check_structure_and_rhythm(raw_prose_lines: list[tuple[int, str]]) -> list[Hit]:
    """2. 节奏与格式“数数硬体检”：引号混用、装饰列表、自造引号概念、机械等长句、句首重复。"""
    hits: list[Hit] = []

    # (a) 引号体系混用检测（§26）
    curly_lines: list[int] = []
    corner_lines: list[int] = []
    straight_lines: list[int] = []
    concept_quotes: list[tuple[int, str]] = []

    # (b) 连续粗体标签列表检测（§24）
    bold_run: list[int] = []

    # 按空行切分自然段用于节奏与句首检测
    paragraphs: list[list[tuple[int, str]]] = []
    current_para: list[tuple[int, str]] = []

    for lineno, line in raw_prose_lines:
        if "“" in line or "”" in line:
            curly_lines.append(lineno)
        if "「" in line or "」" in line:
            corner_lines.append(lineno)
        if line.count('"') >= 2:
            straight_lines.append(lineno)

        for m in SHORT_CONCEPT_QUOTE_RE.finditer(line):
            # 排除前面紧跟说话动词的正常短对白（如：他说：“好的”）
            prefix = line[: m.start()]
            if not SPEECH_LEAD_RE.search(prefix):
                word = m.group(1) or m.group(2)
                concept_quotes.append((lineno, word))

        if BOLD_LABEL_ITEM_RE.match(line):
            bold_run.append(lineno)
        else:
            if len(bold_run) >= 3:
                hits.append(
                    Hit(
                        bold_run[0],
                        "§24 装饰粗体列表",
                        f"连续 {len(bold_run)} 项为“粗体标签+冒号”（正式文书/教程检索骨架可留，纯重复标签建议改散文）",
                    )
                )
            bold_run = []

        stripped = line.strip()
        if not stripped:
            if current_para:
                paragraphs.append(current_para)
                current_para = []
        else:
            current_para.append((lineno, stripped))

    if len(bold_run) >= 3:
        hits.append(
            Hit(
                bold_run[0],
                "§24 装饰粗体列表",
                f"连续 {len(bold_run)} 项为“粗体标签+冒号”（正式文书/教程检索骨架可留，纯重复标签建议改散文）",
            )
        )
    if current_para:
        paragraphs.append(current_para)

    quote_types: list[tuple[str, int]] = []
    if curly_lines:
        quote_types.append(("中文弯引号“”", curly_lines[0]))
    if corner_lines:
        quote_types.append(("直角引号「」", corner_lines[0]))
    if straight_lines:
        quote_types.append(('英文直引号""', straight_lines[0]))
    if len(quote_types) >= 2:
        names = " + ".join(f"{name}(L{ln})" for name, ln in quote_types)
        hits.append(
            Hit(
                min(ln for _, ln in quote_types),
                "§26 引号混用（弱信号）",
                f"同篇混用 {names}（直接引语保留原引号，其余正文请统一）",
            )
        )

    if len(concept_quotes) >= 3:
        sample_words = "、".join(w for _, w in concept_quotes[:4])
        hits.append(
            Hit(
                concept_quotes[0][0],
                "中文专属 自造引号概念较多",
                f"短引号词出现 {len(concept_quotes)} 处（如：{sample_words}），检查是否在造金句概念",
            )
        )

    # (c) 段落内句首机械重复（§11）与连续等长句节奏检测
    for para in paragraphs:
        # 跳过列表、标题或表格段
        if any(
            ln_text.startswith(("#", "-", "*", "+", "|", ">")) or re.match(r"^\d+\.", ln_text)
            for _, ln_text in para
        ):
            continue
        start_line = para[0][0]
        joined = "".join(ln_text for _, ln_text in para)
        sentences = [s.strip() for s in SENTENCE_SPLIT_RE.findall(joined) if len(s.strip()) >= 4]
        if len(sentences) < 3:
            continue

        # 句首前 2 字连续 3 句相同
        for i in range(len(sentences) - 2):
            heads = [re.sub(r"^[“「\"'(\s]+", "", s)[:2] for s in sentences[i : i + 3]]
            if len(heads[0]) == 2 and heads[0] == heads[1] == heads[2]:
                hits.append(
                    Hit(
                        start_line,
                        "§11 句子开头重复",
                        f"连续 3 句以「{heads[0]}」开头（刻意排比可留，机械重复请合并或换主语）",
                    )
                )
                break

        # 连续 4 句长度高度接近（均 >= 10 字，且极差 <= 4 字）
        if len(sentences) >= 4:
            lengths = [len(s) for s in sentences]
            for i in range(len(lengths) - 3):
                window = lengths[i : i + 4]
                if min(window) >= 10 and (max(window) - min(window)) <= 4:
                    hits.append(
                        Hit(
                            start_line,
                            "节奏体检 连续等长句",
                            f"段内连续 4 句字数高度接近（{window} 字），检查是否缺少长短节奏变化",
                        )
                    )
                    break

    return hits


def scan_text(text: str) -> list[Hit]:
    hits: list[Hit] = []
    raw_prose_lines = iter_raw_prose_lines(text)
    dash_lines: list[int] = []

    for lineno, raw_line in raw_prose_lines:
        line = strip_ignored_spans(raw_line)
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

    hits.extend(check_structure_and_rhythm(raw_prose_lines))
    return sorted(hits, key=lambda h: (h.line, h.category))


def extract_numbers(raw_prose_lines: list[tuple[int, str]]) -> set[str]:
    """提取散文中的阿拉伯数字/年份/小数/百分比（跳过列表序号与标题序号）。"""
    nums: set[str] = set()
    for _, line in raw_prose_lines:
        cleaned = LIST_OR_HEADING_PREFIX_RE.sub("", line)
        for m in NUMBER_TOKEN_RE.finditer(cleaned):
            nums.add(m.group(0).replace(",", ""))
    return nums


def extract_direct_quotes(raw_prose_lines: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """提取真正的直接引语（含原始开闭引号），排除短概念标签词（如“赋能”）。"""
    quotes: list[tuple[int, str]] = []
    for lineno, line in raw_prose_lines:
        for m in DIRECT_QUOTE_RE.finditer(line):
            full_quote = m.group(0)
            inner = full_quote[1:-1].strip()
            if not inner:
                continue
            prefix = line[: m.start()]
            has_speech_lead = bool(SPEECH_LEAD_RE.search(prefix))
            has_clause_punct = bool(re.search(r"[，。！？；：,.!?]", inner))
            if has_speech_lead or has_clause_punct or len(inner) >= 8:
                quotes.append((lineno, full_quote))
    return quotes


def compare_texts(original: str, rewritten: str) -> list[Hit]:
    """3. 原稿 vs 改稿防编造/防漏数据与直接引语逐字对账。"""
    issues: list[Hit] = []
    orig_lines = iter_raw_prose_lines(original)
    rew_lines = iter_raw_prose_lines(rewritten)

    orig_nums = extract_numbers(orig_lines)
    rew_nums = extract_numbers(rew_lines)

    added_nums = sorted(rew_nums - orig_nums)
    dropped_nums = sorted(orig_nums - rew_nums)

    if added_nums:
        issues.append(
            Hit(
                1,
                "反编造报警 新增数字/年份",
                f"改稿出现了原稿没有的数字 {added_nums}（若非句式计数转换，必须删除以防编造）",
            )
        )
    if dropped_nums:
        issues.append(
            Hit(
                1,
                "信息守恒提醒 数字未出现",
                f"原稿中的数字 {dropped_nums} 未在改稿出现（核查是否在拆结构时误删有据事实）",
            )
        )

    rew_joined = "\n".join(line for _, line in rew_lines)
    for lineno, quote in extract_direct_quotes(orig_lines):
        if quote not in rew_joined:
            inner = quote[1:-1]
            if inner in rew_joined:
                issues.append(
                    Hit(
                        lineno,
                        "直接引语报警 引号被改动",
                        f"原稿引语 {quote} 的外层引号被替换（铁律要求连同原始引号逐字照抄）",
                    )
                )
            else:
                issues.append(
                    Hit(
                        lineno,
                        "直接引语报警 内容变更或丢失",
                        f"原稿引语 {quote} 在改稿中未逐字保留（核查是否误改标点/字句）",
                    )
                )

    return issues


def run_self_test() -> None:
    sample = """---
title: 赋能测试
---
在当今这个瞬息万变的时代，这不仅仅是一次升级，更是底层逻辑的跃迁。
老铁，泡杯茶慢慢说，让时间安放微光，对系统进行优化以实现效率的提升。
这里有一个破折号——接着第二个破折号——用来连分句。
我本来打算答应——直到看见押金金额。温度 20–25 °C，见 pp. 12–18。
他说：“赋能与抓手不是重点，而是表象。”
她写着："你以为很稳，其实早塌了。"
行内代码 `赋能` 和链接 [说明](https://example.com/赋能) 不应触发。

她记下了那扇门。她记下了门上的锁。她记下了窗台上的灰。

系统完成了第一阶段的模块初始化。团队核对了第二阶段的配置参数表。服务启动了第三阶段的灰度流量池。监控确认了第四阶段的告警阈值线。

- **用户体验：** 用户体验得到改善。
- **系统性能：** 系统性能得到增强。
- **数据安全：** 数据安全得到加强。

我们提出了「注意力底座」、「情绪抓手」与“心智锚点”三个新词。
```
在当今这个时代，赋能全链路，不是 A 而是 B。
```
"""
    hits = scan_text(sample)
    categories = {h.category for h in hits}
    expected_cats = {
        "§1 翻案腔/变形",
        "§4/§5/§32 套路开场或收尾",
        "§17 高频套词/商业黑话",
        "§17 AI 伪文艺词/抽象拟人",
        "§17/中文专属 填充短语与名词化",
        "反假活人感",
        "§12 破折号密集",
        "§11 句子开头重复",
        "节奏体检 连续等长句",
        "§24 装饰粗体列表",
        "§26 引号混用（弱信号）",
        "中文专属 自造引号概念较多",
    }
    missing = expected_cats - categories
    assert not missing, f"自检漏检类别 {missing}，实际命中：{hits}"

    # 验证跳过区域（frontmatter 第 2 行、直接引语第 8/9 行、行内代码第 10 行）未误报词表
    word_hit_lines = {
        h.line
        for h in hits
        if h.category
        in {"§1 翻案腔/变形", "§17 高频套词/商业黑话", "§4/§5/§32 套路开场或收尾"}
    }
    for ignored in (2, 8, 9, 10):
        assert ignored not in word_hit_lines, f"误报了应忽略的第 {ignored} 行：{hits}"

    # 单次破折号和数值范围不应触发提醒
    clean = "我本来打算答应——直到看见押金金额。实验温度控制在 20–25 °C。"
    assert scan_text(clean) == [], f"误报了正常文本：{scan_text(clean)}"

    # 验证 --compare 对账（抓新增编造年份、漏删百分比、改坏直接引语，且不误报被删的短概念标签“赋能”）
    orig = '专家认为所谓“赋能”有效，2024 年故障率下降了 35%。王工说：“先保住核心库，别动网关。”'
    rew_bad = '根据 2019 年调查，故障率显著下降。王工说：「先保住核心库，别动网关。」'
    diff_hits = compare_texts(orig, rew_bad)
    diff_cats = {h.category for h in diff_hits}
    assert "反编造报警 新增数字/年份" in diff_cats, f"未抓到新增编造年份：{diff_hits}"
    assert "信息守恒提醒 数字未出现" in diff_cats, f"未抓到丢失数字：{diff_hits}"
    assert "直接引语报警 引号被改动" in diff_cats, f"未抓到直接引语引号变更：{diff_hits}"
    # 确认“赋能”短标签删除没有被误判为直接引语丢失
    assert all("赋能" not in h.match for h in diff_hits), f"误把短概念引号当直接引语：{diff_hits}"

    rew_good = '研究人员认为该方案有效，2024 年故障率下降了 35%。王工说：“先保住核心库，别动网关。”'
    assert compare_texts(orig, rew_good) == [], f"合格改稿误报对账问题：{compare_texts(orig, rew_good)}"

    print("check-prose.py 三合一自检全部通过")


def read_input(raw_path: str) -> tuple[str, str]:
    if raw_path == "-":
        return "<stdin>", sys.stdin.read()
    path = Path(raw_path)
    if not path.is_file():
        raise SystemExit(f"找不到文件：{raw_path}")
    return str(path), path.read_text(encoding="utf-8")


def print_hits(title: str, hits: list[Hit]) -> None:
    print(f"=== {title}（命中 {len(hits)} 条）===")
    for h in hits:
        print(f"  L{h.line:<4} [{h.category}] {h.match}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="扫描中文成稿 AI 线索、节奏格式体检，以及原稿/改稿防编造与引语对账（仅作提醒）。"
    )
    parser.add_argument("paths", nargs="*", help="待扫描文件路径；传 - 从标准输入读取")
    parser.add_argument(
        "--compare",
        nargs=2,
        metavar=("ORIGINAL", "REWRITTEN"),
        help="对比原稿与改稿（核查新增/丢失数字与直接引语逐字守恒，同时扫描改稿残留线索；任一参数可传 -）",
    )
    parser.add_argument(
        "--compare-stdin",
        action="store_true",
        help="从标准输入读取『原稿\\n===REWRITE===\\n改稿』执行免落盘对账与改稿体检",
    )
    parser.add_argument("--fail-on-hits", action="store_true", help="命中线索或对账告警时返回退出码 1")
    parser.add_argument("--self-test", action="store_true", help="运行内置三合一自检用例")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    if args.compare or args.compare_stdin:
        if args.compare_stdin:
            payload = sys.stdin.read()
            if "===REWRITE===" not in payload:
                raise SystemExit("使用 --compare-stdin 时，请用单独一行 ===REWRITE=== 分隔原稿与改稿")
            orig_text, rew_text = payload.split("===REWRITE===", 1)
            rew_label = "<rewritten>"
        else:
            orig_arg, rew_arg = args.compare
            if orig_arg == "-" and rew_arg == "-":
                raise SystemExit("--compare 的两个参数不能同时为 -（免落盘对比请用 --compare-stdin）")
            _, orig_text = read_input(orig_arg)
            rew_label, rew_text = read_input(rew_arg)

        fidelity_hits = compare_texts(orig_text, rew_text)
        prose_hits = scan_text(rew_text)
        print_hits("原稿 vs 改稿 防编造与引语对账", fidelity_hits)
        print_hits(f"{rew_label} 改稿线索与节奏体检", prose_hits)
        total = len(fidelity_hits) + len(prose_hits)
        if total:
            print("提示：反编造/引语报警需优先核对；其余线索请结合上下文与体裁语域判断。")
        return 1 if (args.fail_on_hits and total > 0) else 0

    if not args.paths:
        parser.print_help()
        return 0

    total_hits = 0
    for raw_path in args.paths:
        label, content = read_input(raw_path)
        hits = scan_text(content)
        total_hits += len(hits)
        print_hits(label, hits)

    if total_hits:
        print("提示：以上仅作检查线索，需结合上下文与体裁语域判断，命中本身不构成修改理由。")
    return 1 if (args.fail_on_hits and total_hits > 0) else 0


if __name__ == "__main__":
    raise SystemExit(main())
