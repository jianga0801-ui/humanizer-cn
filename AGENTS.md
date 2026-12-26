# 维护 humanizer-cn 的约定

本文件说明如何修改 humanizer-cn 而不破坏它的打包或提示词。

## 这个仓库有什么

humanizer-cn 是一个纯 Markdown 的 agent skill，没有构建步骤。`SKILL.md` 是 agent 读取的提示词，是唯一的事实来源。

保持可移植：不要写只适用于某一两个 agent 工具的指令。

## 关键文件

- `SKILL.md` —— 精简主入口（唯一核心事实来源）。含 YAML 元数据、按需参考路由、两条铁律、安全守卫、体裁语域锁定矩阵、按强弱分级并连续编号的 33 个模式紧凑规则与交付前 7 道自检关卡。
- `references/pattern-examples.md` —— 33 个模式的正反改写示例库（按需读取，编号与 `SKILL.md` 严格一一对应）。
- `references/personal-voice.md` —— 「个性与灵魂」与防"假活人感"细则（仅限个人化写作与文学叙事按需读取）。
- `references/eval-rubric.md` —— 深度审计清单、50 分质量评分表与端到端完整示例（仅改写模式展示修改/打分或长文精修时读取；只检测模式严禁读取）。
- `README.md` —— 安装、用法、模式概览、版本历史。
- `.claude-plugin/plugin.json`、`marketplace.json` —— Claude 插件与市场清单。
- `agents/openai.yaml` —— OpenAI 兼容 agent 的显示名与默认提示。
- `scripts/validate-package.py` —— 打包自洽性校验。
- `scripts/check-prose.py` —— 三合一中文成稿体检器：全量扩展词库/句式扫描、节奏格式数数体检（等长句、句首重复、引号混用、装饰列表、自造引号概念）、以及 `--compare` / `--compare-stdin` 原稿 vs 改稿防编造数字与直接引语逐字对账（支持 `--self-test`）。

## 修改规则

- **分层与体积预算**：保持 `SKILL.md` 精简（`validate-package.py` 限制 ≤ 12,000 字符），只放每次必用的核心契约与紧凑规则；多行教学示例、个人化增声指南与 50 分评分表一律放在 `references/` 按需加载，避免常规调用浪费上下文。
- **模式**：从 1 连续编号、无缺口，最强最高频的在前。一个新的 tell 只有在没有现成模式能涵盖它时才单列；优先折进已有模式。增删或重编号任何模式，都要同步更新 `SKILL.md`、`references/pattern-examples.md`（保持 1..N 一一对应）、`references/eval-rubric.md`、`README.md` 的模式概览，以及 `scripts/check-prose.py` 里的 `§N` 标注。校验脚本从 `#### N.` 标题推导模式数，并检查 `SKILL.md` 与 `references/*.md` 的 `§N` 引用是否越界。
- **版本**：`SKILL.md` 的 `metadata.version`、`README.md` 版本历史首条、`.claude-plugin/plugin.json` 的 `version` 三处必须一致。不要把 `version` 写成顶层字段。
- **铁律**：`不编造` 与 `最小有效改动` 是本 skill 的立身之本，**禁止删除或弱化**。校验脚本会检查"不编造"是否在场。
- **反编造红线**：任何新增或修改的"改写后"示例，都**只能使用"改写前"已有的信息**。绝不为了"看起来更具体"而虚构事实、名字、数字、日期、来源，任何示例都不得违反。
- **体裁语域锁定**：禁止删除或弱化 9 类体裁语域矩阵，也不要在规则或检查清单里把正式文书（方案、简历、报告、公文等）写回"改成大白话"；`references/personal-voice.md` 必须保持仅适用于个人化写作与文学叙事的边界。
- **默认输出与只检测模式隔离**：粘贴文本默认只返回最终改写稿（自检与评分在内部静默完成），用户显式要求展示修改或打分时再附说明与评分表；只检测模式不改写、不打分、不猜作者归属。改动任一处都要维持这个隔离。
- **三合一体检脚本**：`scripts/check-prose.py` 承载全量扩展词表、节奏格式数数体检与原稿/改稿防编造对账，默认退出码 `0`（仅作提醒与核对），不要自行添加与 `SKILL.md` 冲突的硬禁令；词表扫描必须持续跳过 YAML、代码块、行内代码、链接 URL 与直接引语。短文本粘贴（< 600 字）靠 `SKILL.md` 锚点词单轮直出，长文本（≥ 600 字）与文件模式按需调用脚本。
- **插件清单与 allowed-tools**：与英文 humanizer 不同，cn 保留 `allowed-tools` 声明，改 YAML 时不要误删；`.claude-plugin/plugin.json` 与 `marketplace.json` 不要加回 `$schema` 字段。
- **历史**：任何行为变化或不明显的修复，都在 `README.md` 版本历史里加一条简短说明。
- **发布前**：运行 `python3 scripts/validate-package.py` 与 `python3 scripts/check-prose.py --self-test`。

## 写作风格

在注释、提示词、文档、描述、校验信息里都用平实语言：结论先行、常用词、主动语态、短句短段、同一个东西用同一个词、要求用"必须"、删掉重复和多余的词。行为相关的示例、被盯上的短语、命令、路径、schema 字段、引用要原样保留。
