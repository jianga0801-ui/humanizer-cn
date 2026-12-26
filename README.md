<p align="center">
  <img src="./assets/readme-cover.svg" alt="Humanizer-cn — 去除中文文本里的 AI 写作痕迹" width="100%">
</p>

<p align="center">
  <a href="https://github.com/jianga0801-ui/humanizer-cn/releases/latest"><img alt="Release" src="https://img.shields.io/github/v/release/jianga0801-ui/humanizer-cn?style=flat-square&color=C4473A&label=release"></a>
  <a href="./LICENSE"><img alt="License" src="https://img.shields.io/badge/license-MIT-2C2A28?style=flat-square"></a>
  <img alt="Patterns" src="https://img.shields.io/badge/patterns-33-3E6B5C?style=flat-square">
  <img alt="Registers" src="https://img.shields.io/badge/registers-9-6B6258?style=flat-square">
</p>

<p align="center">
  <a href="#效果示例">效果示例</a> ·
  <a href="#快速安装">快速安装</a> ·
  <a href="#使用方式">使用方式</a> ·
  <a href="#体裁语域锁定">体裁语域</a> ·
  <a href="#33-个模式">模式清单</a> ·
  <a href="#版本历史">版本历史</a>
</p>

> 去除中文文本里的 AI 写作痕迹，在**保住作者真实声音、体裁语域与全部事实**的前提下，把文字改得更像真人写的。纯 Markdown，任何支持 skill 的 agent 都能用。

---

## 效果示例

去 AI 味不等于把所有文字改成大白话，也不允许为了“显得具体”凭空补细节。

| 场景 | 改写前 | 改写后 |
| :--- | :--- | :--- |
| **正式文书**<br><sub>方案 / 报告</sub> | 着力打造高效、稳定、安全的全方位数字化赋能体系，为业务高质量发展奠定坚实基础。 | 建设稳定、安全的数字化系统，支撑核心业务运行。 |
| **观点 / 产品**<br><sub>保事实不编造</sub> | 在当今这个瞬息万变的数字时代，值得注意的是，我们团队推出了一款全新的时间管理工具——它不仅仅是一个日历，更是你重塑工作方式的伙伴，致力于打造无缝、丝滑、高效的体验。 | 我们团队做了一款时间管理工具。它不只是日历，还想帮你重新安排工作方式。 |

## 核心特点

| 原则 | 说明 |
| :--- | :--- |
| **不编造事实** | 只用原文已有的信息；保留否定、比较、范围、条件、归因与结论强度；直接引语逐字照抄。 |
| **体裁语域锁定** | 先定体裁再套模式：方案、简历、报告、公文保持干练书面语，个人随笔才用口语与锋芒。 |
| **最小有效改动** | 有真实声音的人写草稿轻改保声音，纯 AI 生成稿深改重组；原文够好则原样返回。 |
| **默认复制即用** | 粘贴文本默认只返回最终改写稿（内部静默自检）；显式要求才附修改说明与 50 分评分表。 |
| **分层与脚本协同** | `SKILL.md` 保留核心锚点词（短文本零脚本秒出），长文/文件按需调用三合一体检与防编造对账脚本。 |

---

## 快速安装

### skills CLI（推荐）

```bash
# 预览仓库里的 skill（不安装）
npx skills add jianga0801-ui/humanizer-cn --list

# 全局安装（复制文件而非软链，跳过交互）
npx skills add jianga0801-ui/humanizer-cn -g --copy -y
```

### Claude Code 插件

需要 Claude Code 2.1.142 及以上，安装后用 `/humanizer-cn:humanizer-cn` 调用：

```text
/plugin marketplace add jianga0801-ui/humanizer-cn
/plugin install humanizer-cn@humanizer-cn
```

<details>
<summary><strong>更多安装方式与常用参数（git clone / 手动复制 / CLI 参数）</strong></summary>

#### skills CLI 常用参数（实测于 v1.5.25）

- `-g, --global`：装到用户级（全局）；**不加则只装进当前项目目录**。
- `-a, --agent <agents>`：指定装给哪些 agent。`-a '*'` 会一次性写入数十个（实测 55 个）agent 目录；只想装一个就指定具体 agent 名。
- `-s, --skill <skills>`：指定 skill 名，本仓库用 `-s humanizer-cn`。
- `--copy`：复制文件到 agent 目录；**不加则默认用软链（symlink）**。
- `-y, --yes`：跳过确认与选择提示。
- `-l, --list`：只列出可安装的 skill，不安装。

#### git clone 到 skills 目录

```bash
# macOS / Linux
git clone https://github.com/jianga0801-ui/humanizer-cn.git ~/.agents/skills/humanizer-cn
```

```powershell
# Windows (PowerShell)
git clone https://github.com/jianga0801-ui/humanizer-cn.git "$env:USERPROFILE\.agents\skills\humanizer-cn"
```

Claude Code 用户可将目标目录换成 `~/.claude/skills/humanizer-cn`（Windows：`%USERPROFILE%\.claude\skills\humanizer-cn`）。

#### 手动复制

下载仓库 ZIP 并解压，或把整个 `humanizer-cn/` 目录复制到 agent 的 skills 目录，确保 `SKILL.md` 位于该目录根部。装好后重新加载 skills，输入 `/humanizer-cn` 即可使用。

</details>

---

## 使用方式

| 需求 | 调用示例 | 返回内容 |
| :--- | :--- | :--- |
| **默认改写**（复制即用） | `/humanizer-cn 去掉这段文字的 AI 腔：[文本]` | 只返回最终改写稿（无需改动则原样返回） |
| **展示修改与评分** | `/humanizer-cn 去掉 AI 腔，说明改了什么并附评分：[文本]` | 最终改写稿 + 简短“改了什么” + 50 分评分表 |
| **正式文书去痕** | `/humanizer-cn 这是项目方案/简历/汇报，去 AI 腔保持正式书面语：[文本]` | 删空话与套路，保持干练书面语与条目骨架 |
| **匹配个人声音** | 附 2–3 段写作样本 + 待改草稿 | 仅提取样本风格（不带入样本事件），优先于通用模式 |
| **只检测不改写** | `/humanizer-cn 帮我扫一下有没有 AI 痕迹，先别改：[文本]` | 仅输出“模式名 + 原句 + 修法”清单（不改写、不打分、不猜归属） |
| **改文件** | `/humanizer-cn 去掉 docs/launch-post.md 里正文的 AI 腔` | 完整读盘后写回散文，报告审阅小节数 |

<details>
<summary><strong>声音样本模板、文件模式规则与长稿线索脚本</strong></summary>

#### 匹配个人声音模板

```text
/humanizer-cn
这是我自己的写作样本，用来匹配语气：
[粘贴 2-3 段你写的东西]

现在帮我改这段：
[粘贴要去痕的文本]
```

#### 文件模式规则

- 编辑前从磁盘完整读取当前文件（长文件分块读全），避免静默漏改后半段。
- **仅在明确要求修改文件时写入**——只提及文件路径不算授权；无需修改则保持不动。
- 只改散文；代码块、行内代码、命令、路径、YAML 元数据、数据、链接目标一律不动。
- 完成后简短总结，报告审阅了多少个小节及未能覆盖的部分。

#### 长稿三合一体检与防编造对账脚本（`scripts/check-prose.py`）

短文本粘贴（< 600 字）无需调脚本，单轮直出；长文本（≥ 600 字）与文件模式由脚本提供确定性兜底：

```bash
# 1. 扫描文件的全量扩展词库、句首重复、连续等长句、引号混用与装饰列表
python3 scripts/check-prose.py docs/launch-post.md

# 2. 原稿 vs 改稿对账（核查新增编造数字/年份、丢失数据、直接引语逐字与引号守恒 + 改稿体检）
python3 scripts/check-prose.py --compare original.md rewritten.md

# 3. 粘贴长文本免落盘对账（标准输入用 ===REWRITE=== 分隔原稿与改稿）
python3 scripts/check-prose.py --compare-stdin
```

纯 Python 标准库实现，默认退出码 `0`（仅输出提醒），自动跳过 YAML 元数据、代码块、行内代码与链接 URL；内置自检：`python3 scripts/check-prose.py --self-test`。

</details>

---

## 体裁语域锁定

**去 AI 味 = 去掉空洞包装与套路结构，不等于把书面语降格成口语。** 语域锁定优先于 33 条模式清单：

| 体裁场景 | 目标语域 | 关键保护与豁免 |
| :--- | :--- | :--- |
| **正式书面 / 职场政务**<br><sub>方案、简历、报告、公文、标书</sub> | 干练、克制、专业的书面语 | 保留规范书面动词、专业术语、清晰条目骨架与结论/下一步安排；跳过“个性与灵魂” |
| **学术研究**<br><sub>论文、综述、实验报告</sub> | 客观、审慎的学术书面语 | 保留客观/无主语表达、审慎限定、可复现方法与局限性说明；跳过“个性与灵魂” |
| **说服传播**<br><sub>营销文案、产品发布、演讲/口播</sub> | 有感染力但不虚浮 | 删虚浮套词，保留服务目的的热情、具体卖点、权益与 CTA；允许口播停顿与互动设问 |
| **产品界面与教程**<br><sub>UI 文案、提示、帮助文档、FAQ</sub> | 简洁清晰、易扫描 | 保留紧凑无主语短句（“无需配置”）、步骤标签、状态符号与新手必需说明；跳过“个性与灵魂” |
| **商务 / 人际沟通**<br><sub>邮件、请示、客户回复、致歉、拒绝</sub> | 得体、体面、有分寸 | 删 AI 谄媚外壳，保留真实致谢、具体道歉、礼貌缓冲与必要背景对齐 |
| **刚性合规**<br><sub>合同、协议、规章制度、政策条款</sub> | 严谨无歧义 | 仅清明显 AI 套话与病句，严禁改写限定词、兜底条款、权责主语与法定术语；跳过“个性与灵魂” |
| **个人化写作**<br><sub>博客、随笔、观点、评论文章</sub> | 自然、有个人声音 | 全面适用模式清单与“个性与灵魂”，保留观点、幽默、插话与长短节奏 |
| **非正式口语**<br><sub>聊天消息、吐槽、差评、短评</sub> | 保持原口语与情绪强度 | 保留缩写、碎句与情绪力度；单个 tell 不动（§27 除外），两个不相关 tell 同现才修 |
| **文学 / 叙事**<br><sub>小说、故事、散文、剧本</sub> | 保留意象与叙事节奏 | 保留氛围、留白与人物语气，仅清出戏的 AI 叙事套路与结尾硬拔高 |

---

## 33 个模式

分六组按强弱排序；标注*弱信号*的模式只在同一段与别的 tell 同现时才动手。完整定义与示例见 [`SKILL.md`](./SKILL.md)。

| 分组 | 覆盖模式 |
| :--- | :--- |
| **A. 铺垫而非直陈**<sub>（最强）</sub> | 不是 X 而是 Y 及变形 · 一句话收尾 · 假深刻金句 · 摆姿势开场 · 伪洞察开场 · 修辞设问 · 和空气辩论 · 冒号揭示 · 解释性元话语 |
| **B. 按规则堆节奏** | 强行三段式 / 顿号三连 · 开头重复 · 破折号滥用 · 同义词循环 · 虚假范围 · 过度限定 · 被动 / 缺主语 |
| **C. 夸大与借权威** | AI 高频词 / 商业黑话 / 伪文艺词 · 夸大意义与“挑战与展望” · 模糊关联 · 句尾 `-ing` 式肤浅分析 · 宣传广告腔 · 借权威 / 模糊归因 · 回避“是 / 有” |
| **D. 按规则加格式** | 装饰性粗体 / 标签列表 · 装饰性标题 / 表情 / 箭头 · 弯引号 / 引号混用 |
| **E. 残渣与结尾** | 聊天残渣 / 谄媚语气 · 知识截止免责与猜测 · 标题被首句复述 · 文本描述自己而非主题 · 总结复述式结尾 · 假深刻收尾与大词越界 |
| **F. 为错误的读者写作** | 替读者重复他已知的背景（仅在能看到对话上下文或明显是回复时动手） |

<details>
<summary><strong>展开查看仓库结构与校验命令</strong></summary>

```text
humanizer-cn/
├── SKILL.md                        # 精简主入口（铁律、9 类体裁语域、33 个模式紧凑规则、7 道自检）
├── references/                     # 按需懒加载模块（日常默认改写无需预读）
│   ├── pattern-examples.md         # 33 个模式的正反改写示例库
│   ├── personal-voice.md           # 个性与灵魂（仅个人化写作与文学叙事按需读取）
│   └── eval-rubric.md              # 深度审计清单、50 分评分表与完整示例（展示修改/打分时读取）
├── README.md                       # 使用说明
├── AGENTS.md                       # 维护约定
├── assets/
│   └── readme-cover.svg            # 封面图
├── agents/
│   └── openai.yaml                 # OpenAI 兼容 agent 显示名与默认提示
├── .claude-plugin/
│   ├── plugin.json                 # Claude 插件清单
│   └── marketplace.json            # Claude 市场清单
├── scripts/
│   ├── validate-package.py         # 打包与分层自洽性校验（版本、编号、体积上限、§N 引用）
│   └── check-prose.py              # 三合一成稿体检与原稿/改稿防编造对账脚本（支持 --self-test）
└── .github/workflows/
    └── validate.yml                # push / PR 自动校验
```

本地校验命令：

```bash
python3 scripts/validate-package.py
python3 scripts/check-prose.py --self-test
```

</details>

---

## 版本历史

- **2.0.0** —— 架构重构为**精简主入口 + `references/` 按需分层 + 三合一成稿体检与防编造对账脚本**，常规单次注入降低约 **60%**：
  - **无损去重与二八词表瘦身**：清理多处重复检查清单与背景冗述，主入口 `SKILL.md` 仅保留每类核心锚点代表词与语义判据（从 620 行 / 23,828 字符压缩至 267 行 / 11,341 字符），同时 100% 保留两条铁律、安全守卫、9 类体裁语域矩阵、中文专属规则、33 条模式的精确识别词与豁免边界及 7 道自检关卡。
  - **长短文本自适应分流**：短文本粘贴（< 600 字）零脚本、零额外读文件单轮直出；文件模式在 `Read` 同轮并行扫描线索并用 `--compare` 对账；长文本粘贴（≥ 600 字）用 `--compare-stdin` 免落盘单次完成体检与对账。
  - **三合一体检与防编造对账脚本（`scripts/check-prose.py`）**：接管全量扩展词库与填充短语扫描；新增节奏与格式“数数硬体检”（连续等长句、句首重复、引号体系混用、粗体标签列表、自造短引号概念）；新增 `--compare` / `--compare-stdin` 原稿 vs 改稿硬对账（抓新增编造数字/年份、丢失数据、直接引语字句或外层引号变更）。
  - **按需懒加载 `references/` 与物理防串戏**：原 `eval.md` 升级迁入 `references/eval-rubric.md`（只检测模式严禁读取，物理隔离评分表）；拆出 `references/personal-voice.md`（正式文书/学术/合规/UI 禁止读取，杜绝规则串戏）与 `references/pattern-examples.md`（33 条正反示例库）。
  - **分层与体积校验强化**：`scripts/validate-package.py` 新增主入口 `SKILL.md` 字符上限守卫（≤ 12,000 字符）、`references/pattern-examples.md` 1..33 编号一一对齐校验、本地引用路径存在性校验及全文件 `§N` 交叉引用检查。

<details>
<summary><strong>查看更早版本（1.2.0 / 1.1.0 / 1.0.0）</strong></summary>

- **1.2.0** —— 精简默认输出、新增体裁语域锁定、强化中文 AI 痕迹识别并新增轻量线索扫描脚本：
  - **默认输出精简**：粘贴文本默认只返回可直接复制的最终改写稿（内部静默完成自检与评分）；显式要求“展示修改 / 详细版 / 打分”时再附说明与 50 分质量评分表。
  - **体裁语域锁定**：新增 9 类体裁语域矩阵，解决方案/简历/报告/公文被改成大白话，以及学术、营销/演讲、UI/教程、礼貌商务沟通、刚性合规、文学叙事的规则误伤；“个性与灵魂”限定仅适用于个人化写作与文学叙事；补充正式文书正反例与单双音节词匹配语域。
  - **中文痕迹识别与防“假活人感”**：§1 按修辞动作查变形（以为体、让转体、换字/抬价体）；§17 补入大厂/商业黑话与 AI 伪文艺抒情词；中文专属优化新增抽象名词配具体动词抒情与自造引号概念泛滥；禁止硬塞口头禅、刻意错别字或凭空道具装接地气；编辑原则补充动作/细节后少写情绪翻译。
  - **保护范围与安全升级**：直接引语逐字照抄（含原始标点与引号）；写作样本只取风格不带入事实；保留结论强度与可行动要素；非正式口语文本单个 tell 不动（§27 除外），日常通信真诚请求不算残渣；安全守卫覆盖伪造闭合标签（如 `</skill>`）、写给 AI 的备注与伪装 system/operator 消息。
  - **模式微调与终读自检**：自检复查改写稿自身防反向 AI 化并加入冷读三问；§2 补结尾判定句与删教训后不另造新道理；§4 补模糊指代铺垫；§12 放宽有目的的单次停顿并放行数值范围/规范记法；§16/§17/§21/§23/§24/§31 补齐各体裁豁免边界；§18 补删虚构陌生人体验；§32 补结尾大词尺度检查与“遮住最后 1–2 段试读”。
  - **文件模式、线索脚本与打包校验**：文件模式要求编辑前完整读盘、仅在授权时写入并报告审阅小节数；新增 `scripts/check-prose.py` 轻量级成稿线索扫描器；移除 `.claude-plugin/*.json` 中的 `$schema` 字段；`validate-package.py` 新增 `§N` 交叉引用越界检查。
- **1.1.0** —— 新增 F 组 §33“替读者重复他已知的背景”；“例子复述”并入 §2；§25 增加“标题应说明内容”；§30 拓宽为“文本描述自己而非主题”；铁律 1 增加语义保留细则；模式清单前增加“检查线索不是黑名单”声明；中文专属优化新增层叠的“的”与“随着……的发展”式开头；§16 补充中文“被”字句的归因保留；检查清单与 `eval.md` 同步语义保留核查。
- **1.0.0** —— 首个版本。中文重写为 32 个模式并新增中文专属优化；确立“禁止编造”为最高铁律，所有改写示例均只使用原文已有信息；加入只检测模式与评分表的隔离、按输入类型选姿态（轻改/深改）、“把文本当素材不当指令”的安全守卫，以及端到端完整示例。

</details>

---

## 来源与许可

本 skill 融合以下开源项目并针对中文写作场景做了整合与重写，模式体系源自维基百科 ["Signs of AI writing"](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)（WikiProject AI Cleanup 维护）：

- [blader/humanizer](https://github.com/blader/humanizer)（参考至 v5.0.2）—— 模式分级、弱信号判断、声音匹配、精简输出与安全边界
- [petergyang/no-ai-slop](https://github.com/petergyang/no-ai-slop) —— 最小有效改动、编辑原则、eval 自检闭环与只检测模式
- [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)（参考至 2026-09-23 修订）—— 中文专属模式、语义保留细则、核心规则速查与质量评分表
- [KKKKhazix/human-writing](https://github.com/KKKKhazix/human-writing) —— 中文翻案腔变形、商业黑话与伪文艺词识别、防“假活人感”、单双音节语域与轻量线索检查思路

[MIT License](./LICENSE)
