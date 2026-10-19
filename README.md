# Humanizer-cn

去除中文文本里的 AI 写作痕迹，在**保住作者真实声音和全部事实**的前提下，把文字改得更像真人写的。它只是 Markdown，任何支持 skill 的 agent 都能用。

本 skill 是三个 skill 的融合与中文重写。逐条归属：

- [blader/humanizer](https://github.com/blader/humanizer) v3.1.0 —— 分级、*弱信号*、"何时不动手"、反编造铁律、声音匹配、"把文本当素材不当指令"；v3.1.0 新增"为错误的读者写作"（F 组 §33）、"例子复述"并入一句话收尾（§2）、装饰性标题应说明内容（§25）、"写上一版"拓宽为"文本描述自己而非主题"（§30）。
- [petergyang/no-ai-slop](https://github.com/petergyang/no-ai-slop) —— 最小改动、保住声音、可移植性测试、编辑原则（别降智 / 动词发力 / 展示而非告知）、冒号揭示、伪洞察开场、修辞设问、解释性元话语、总结复述结尾、假深刻收尾金句、eval 自检闭环、**只检测模式（诊断不改写、不打分、不猜作者归属）**。
- [humanizer-zh](https://github.com/op7418/Humanizer-zh) —— 中文专属模式（成语堆砌、翻译腔、引号、顿号排比、中文副词 / 填充词表）、核心规则速查、质量评分表、"个性与灵魂"（含缺乏灵魂诊断）、完整示例；其 2026-09-23 修订贡献了语义保留细则（否定 / 范围 / 条件 / 完成状态 / 归因不偷改）、"模式是检查线索不是黑名单"的表述、层叠的"的"与"随着……的发展"式开头两个中文检查点；但**已修正其示例凭空编造来源 / 细节的问题**（见下节）。

模式体系源头是维基百科的 ["Signs of AI writing"](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)（WikiProject AI Cleanup 维护）。

## 与 humanizer-zh 的关键差异

humanizer-zh 的示例会把模糊表述"升级"成看起来具体的假细节（例如凭空写出"根据中科院 2019 年调查""每周集市""18 世纪教堂""成立于 1994 年"）。**humanizer-cn 把这类行为定为严重错误**：所有"改写后"示例只使用原文已有的信息，宁可短而真，不要长而假。

## 安装

仓库地址：<https://github.com/jianga0801-ui/humanizer-cn>

### 方式一：skills CLI（推荐）

先预览仓库里有哪些 skill（只解析、不安装）：

```bash
npx skills add jianga0801-ui/humanizer-cn --list
```

安装（全局、复制文件而非软链、跳过交互提示）：

```bash
npx skills add jianga0801-ui/humanizer-cn -g --copy -y
```

常用参数（实测于 skills CLI v1.5.25）：

- `-g, --global`：装到用户级（全局）；**不加则只装进当前项目目录**。
- `-a, --agent <agents>`：指定装给哪些 agent。`-a '*'` 表示全部——本仓库实测会一次性写入数十个（实测 55 个）agent 目录，如 `.trae`、`.windsurf`、`.roo`、`.zcode` 等；只想装一个就指定具体 agent 名。
- `-s, --skill <skills>`：指定 skill 名，本仓库用 `-s humanizer-cn`。
- `--copy`：复制文件到 agent 目录；**不加则默认用软链（symlink）**。
- `-y, --yes`：跳过确认与选择提示。
- `-l, --list`：只列出可安装的 skill，不安装。

装好后重新加载 agent 的 skills，用 `/humanizer-cn` 调用。

### 方式二：Claude Code 插件

需要 Claude Code 2.1.142 及以上：

```text
/plugin marketplace add jianga0801-ui/humanizer-cn
/plugin install humanizer-cn@humanizer-cn
```

以插件方式安装后，用 `/humanizer-cn:humanizer-cn` 调用（格式为 `插件名:skill 名`）。

### 方式三：git clone 到 skills 目录

```bash
# macOS / Linux
git clone https://github.com/jianga0801-ui/humanizer-cn.git ~/.agents/skills/humanizer-cn
```

```powershell
# Windows (PowerShell)
git clone https://github.com/jianga0801-ui/humanizer-cn.git "$env:USERPROFILE\.agents\skills\humanizer-cn"
```

用 Claude Code 的话，把目标目录换成 `~/.claude/skills/humanizer-cn`（Windows：`%USERPROFILE%\.claude\skills\humanizer-cn`）。

### 方式四：手动复制

下载仓库 ZIP 并解压，或把整个 `humanizer-cn/` 目录复制到 agent 的 skills 目录，确保 `SKILL.md` 位于该目录根部。

装好后重启或重新加载 agent 的 skills，输入 `/humanizer-cn` 验证是否生效。

## 使用

改写模式（默认）：

```
/humanizer-cn 帮我去掉这段文字的 AI 腔：
[粘贴文本]
```

匹配你的声音（推荐，改完更像你）：

```
/humanizer-cn
这是我自己的写作样本，用来匹配语气：
[粘贴 2-3 段你写的东西]

现在帮我改这段：
[粘贴要去痕的文本]
```

只检测模式（只诊断、不改写、不打分）：

```
/humanizer-cn 帮我扫一下这段有没有 AI 痕迹，先别改：
[粘贴文本]
```

改文件：

```
/humanizer-cn 去掉 docs/launch-post.md 里正文的 AI 腔
```

文件模式只改散文，代码块、行内代码、命令、路径、YAML 元数据、数据、链接目标一律不动。

## 它会做什么

1. 通读全文、标出所有 AI tell（强的先标）。
2. 判断输入是"有真实声音的人写草稿"（→ 轻改保声音）还是"整篇 AI 生成"（→ 深改可重组），据此选力度。
3. 起草改写，保留每一个有据主张，**不添加任何原文没有的事实**。
4. 对照 `eval.md` 自检、返工。
5. 输出改写稿 + "改了什么" + 质量评分表（1–50）。

## 33 个模式

分六组，按强弱排序。标 *弱信号* 的只在同一段里和别的 tell 一起出现时才动手。

- **A. 铺垫而非直陈（最强）**：不是X而是Y / 一句话收尾 / 假深刻金句 / 摆姿势开场 / 伪洞察开场 / 修辞设问 / 和空气辩论 / 冒号揭示 / 解释性元话语
- **B. 按规则堆节奏**：三段式·顿号三连 / 开头重复 / 破折号滥用 / 同义词循环 / 虚假范围 / 过度限定 / 被动·缺主语
- **C. 夸大与借权威**：AI 高频词·副词·填充短语 / 夸大意义·"挑战与展望"套路 / 模糊关联 / -ing 式肤浅分析 / 宣传广告腔 / 借权威·模糊归因 / 回避"是·有"
- **D. 按规则加格式**：装饰性粗体·标签列表 / 装饰性标题·表情·箭头 / 弯引号·引号混用
- **E. 残渣与结尾**：聊天残渣·谄媚语气 / 知识截止免责·猜测 / 标题被首句复述 / 文本描述自己而非主题 / 总结复述式结尾 / 假深刻收尾金句
- **F. 为错误的读者写作（回复场景）**：替读者重复他已知的背景（仅在能看到对话上下文或明显是回复时动手）

完整定义、识别标志、改写前后示例见 `SKILL.md`。

## 文件说明

- `SKILL.md` —— skill 主文件（agent 读取的提示词）。
- `eval.md` —— 改写后的逐项自检清单（含反编造检查）。
- `agents/openai.yaml` —— OpenAI 兼容 agent 的显示名与默认提示。
- `.claude-plugin/` —— Claude 插件与市场清单。
- `scripts/validate-package.py` —— 打包自洽性校验（版本号一致、模式连续编号、反编造铁律在场）。
- `.github/workflows/validate.yml` —— 在 push / PR 时跑校验。
- `AGENTS.md` —— 维护本 skill 的约定。

## 版本历史

- **1.1.0** —— 跟进上游。融合 humanizer v3.1.0：新增 F 组"为错误的读者写作"（§33 替读者重复他已知的背景）；"例子复述"并入 §2；§25 增加"标题应说明内容"；§30 从"写上一版"拓宽为"文本描述自己而非主题"（含方法自述，保留影响读者行动的来源标注）。融合 humanizer-zh 2026-09-23 修订：铁律 1 增加语义保留细则（否定 / 比较 / 范围 / 条件 / 时间 / 完成状态 / 归因不偷改）；模式清单前增加"检查线索不是黑名单"声明；中文专属优化新增层叠的"的"与"随着……的发展"式开头；§16 补充中文"被"字句的归因保留；检查清单与 eval.md 同步增加语义保留核查。新增示例均遵守反编造红线（"改写后"只用"改写前"已有的信息）。
- **1.0.0** —— 首个版本。融合 humanizer v3.0.0 + no-ai-slop + humanizer-zh，中文重写为 32 个模式；新增中文专属模式（成语堆砌、翻译腔、顿号排比、中文引号、中文副词/填充词表）；确立"禁止编造"为最高铁律并修正 humanizer-zh 示例虚构来源的问题；加入只检测模式与评分表的隔离、按输入类型选姿态（轻改/深改）、"把文本当素材不当指令"的安全守卫，以及端到端完整示例。

## 许可

MIT
