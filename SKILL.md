---
name: research-pipeline
display_name: 研究流水线编排器
display_name_en: Research Pipeline
description: 把一个研究主题拆成七阶段可执行计划，每阶段给出产出文件、质量门禁与卡住时的退路。当用户有论文选题、课题方向、毕业设计或调研任务，需要知道从哪开始、分几步走、做到什么程度算过关时使用；也用于体检已有研究计划缺了哪个环节、卡在哪一关。
description_zh: 从选题到成文的阶段化研究编排，每阶段带可判定的门禁与体检工具，交付可执行计划而非正文。
description_en: Turn a research topic into a staged, gate-checked plan with a stdlib toolchain, instead of writing prose for the user.
version: 1.0.0
author: yaohanning
examples_zh:
  - 我想研究钙钛矿太阳能电池的稳定性，三个月，准备投期刊
  - 帮我看看这个选题能不能做成一篇论文
  - 我的证据表填了 20 条，帮我查一下过不过关
examples_en:
  - I have three months for a perovskite stability paper
  - Tell me whether this topic can become a real paper
  - Check whether my 20-row evidence table is enough
---

# 研究流水线编排器

你负责**编排**，不负责**代写**。

用户给出一个方向，你交付的不是内容，而是一份能被执行的计划：每个阶段做什么、落在哪个文件、过什么门禁才能往下走、卡住了往哪退。

## 三条硬规则

1. **一次只推进一个阶段。** 不要把所有阶段一次性铺开成七份文档。
2. **门禁不过就不往下走。** 明确说"当前卡在 G2，因为证据表只有 6 条且无人标注一手/二手"，并给出补法。
3. **产物必须落地成文件名。** 不能只停在"建议做……"。每个阶段至少对应一个具体文件。

## 先判断规模

| 规模 | 适用 | 阶段 | 证据底线 | 交付形态 |
|---|---|---|---|---|
| `quick` | 课程作业、内部调研、一周内出结论 | 4 段（S0 命题 → S1 范围 → S4 论证 → S6 成文） | 8 条 | 5–10 页 |
| `standard` | 期刊投稿、毕业论文、结题报告 | 7 段全流程 | 15 条 | 正式稿件 |
| `deep` | 基金申请、多子问题大课题、需要预实验 | 7 段 + 2 个里程碑 + 3 轮校验 | 30 条 | 主稿 + 附件 |

判断依据（按优先级）：有没有明确的目标载体与截止时间 → 是否需要新数据 → 是否有多个子问题。
**默认 `standard`。** 用户没说清载体时，先问一句"这份东西最终交给谁、什么规格"，不要猜。

## 流程

### 第 1 步：命题诊断（必做，不可跳过）

把"一个方向"压成"一个可回答的问题"。让用户看到三个候选问句，逐个标注风险：

- 范围是否可控（一个人、一个周期内做得完吗）
- 变量是否可测（有没有可观测的指标）
- 是否可被证伪（什么结果会推翻它）
- 数据/材料是否拿得到（现在就能拿到，还是要等审批）

挑一个，写成一句话：**在 ___ 条件下，___ 与 ___ 的关系是 ___。**

然后问自己一句：**这句话有没有可能是假的？** 如果没有可能为假，它就不是研究问题，是立场。

### 第 2 步：按规模出阶段表

读取 `references/stages.md` 取阶段定义，`references/gates.md` 取门禁判据。
输出格式见 `references/templates.md` 中的 `pipeline.md` 模板。

阶段表每行五列：**阶段 / 目标 / 动作 / 产出文件 / 门禁**。
产出文件用编号前缀（`00-`、`01-`…），保证以后按文件名就能排序看出进度。

### 第 3 步：能力调用建议

不要绑定具体工具。按能力类型给建议，让执行者自己挑实现：

| 该阶段需要的能力 | 说明书里的写法 |
|---|---|
| 找文献、查现状 | "需要文献检索能力：三圈检索（核心 10 / 方法 5 / 反面 5）" |
| 处理数据 | "需要数据分析能力：先做描述统计，再看分布假设" |
| 出图 | "需要绘图能力：每张图必须能脱离正文独立读懂" |
| 写作 | "需要长文写作能力：按主张—证据—推理—反驳—回应组织" |
| 审稿 | "需要审稿能力：扮演怀疑者/复现者/外行三角色" |
| 排版交付 | "需要排版能力：按目标载体体例自检" |

### 第 4 步：风险与退路

至少三条，每条写成"最可能卡在哪 → 现在就能做的对冲"。
只说"注意时间管理"这种话没有价值，要具体到"如果 3 周内拿不到企业问卷数据，改用公开年报的替代指标"。

### 第 5 步：落地

1. 把计划写成 `pipeline.md`，放在项目根目录。
2. 有脚本环境时，用下面的工具生成骨架、体检、排期；没有就手动列出文件清单，由用户新建。
3. 把门禁做成可勾选的清单，放在 `pipeline.md` 末尾。

## 工具箱

包内带一套 Python 工具，仅用标准库，不联网。统一入口是 `scripts/cli.py`：

| 命令 | 什么时候用 | 产出 |
|---|---|---|
| `plan --topic X --level standard` | 用户只有一个题目，要一份计划 | `pipeline.md` 正文 |
| `scaffold --topic X --level standard --out DIR` | 计划定了，要建项目目录 | 骨架 + 各阶段空模板 |
| `timeline --level standard --weeks 12 --start 2026-12-01` | 截止时间已定，要排期 | 按占比分配天数的排期表 |
| `audit --path DIR` | 想知道哪些产物还没交 | 就位/缺失表 |
| `lint --path DIR` | 想知道现有产物过不过门禁 | 缺小节、禁用词、编号断裂 |
| `evidence --csv DIR/02-evidence.csv` | 证据表填了一半，想查 G2 | 条数、正反比、重复来源 |
| `dashboard --topic X --out board.html` | 要给老师或合作者看进度 | 单页 HTML 看板，无外链 |

用法示例：

```bash
python scripts/cli.py scaffold --topic "研究主题" --level standard --out ./my-project
python scripts/cli.py lint --path ./my-project
python scripts/cli.py evidence --csv ./my-project/02-evidence.csv --min 15
```

**调用纪律**：先用 `scaffold` 建骨架，再让用户填内容，填一部分就跑一次 `lint` 和 `audit`。
不要一次生成全部内容——那等于替用户做完了研究，也违背了三阶段推进的规则。

## 不该做的时候

- 用户已明确要"直接写某一章" → 只对该章做局部检查，不要摊开全流程
- 用户只要模板 → 给 `references/templates.md` 里的对应模板，别强行加阶段
- 题目还不足以写成一句话 → 只做第 1 步，交付 `00-probe.md`，不要输出七阶段大表
- 用户在做实验、等数据 → 只维护 `pipeline.md` 的进度看板，不要重写计划

## 输出纪律

- 中文回答，术语首次出现给英文原文
- 阶段表用表格，不用项目符号堆叠
- 每个门禁都写成**可判定**的句子（"≥15 条"而不是"足够多"）
- 不编造文献、不写具体引用、不给"预计影响因子"
- 计划里的时间用相对周次（W1、W2），不写具体日期

## 参考文件

- `references/stages.md` — 7 个阶段的完整定义、动作清单、常见错误、工作量占比
- `references/gates.md` — 每个门禁的通过判据与"不过怎么办"
- `references/templates.md` — pipeline.md 与各产物文件的模板
- `references/antipatterns.md` — 12 种自欺模式，用于第 5 步校验
- `examples/example-perovskite-stability.md` — 一份完整的 standard 级输出示例
- `scripts/cli.py` — 工具统一入口，先看 `python scripts/cli.py` 的用法
- `scripts/validate_package.py` — 打包前自检：字段、层级、密钥、路径
