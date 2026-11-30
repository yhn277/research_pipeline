# Research Pipeline · 研究流水线编排器

> 不是帮你写论文，是帮你决定**先做什么、做到什么程度算过关**。

仓库：https://github.com/yhn277/research_pipeline

多数写作工具从"写"开始。真正拖垮研究的，是写之前那几步：题目没压成一个可证伪的问题、证据只找了支持自己的、方法没有判定规则、局限留到审稿人手里。

这个 skill 把研究拆成七个阶段，每一段都有：明确动作、指定产出文件、**必须通过才允许往下走的门禁**。

---

## 它到底输出什么

一份 `pipeline.md`，加上一套可勾选的门禁记录。

```markdown
| 阶段 | 目标 | 动作 | 产出文件 | 门禁 |
|---|---|---|---|---|
| S0 命题诊断 | 把方向压成一个可回答、可证伪的问题 | 写 3 个候选问句… | `00-probe.md` | G0 命题关 |
| S1 范围与假设 | 立起可检验的假设，明确排除项 | 拆变量、给操作化定义… | `01-scope.md` | G1 范围关 |
| S2 证据地图 | 知道领域已有什么、缺什么、争议在哪 | 三圈检索、建证据表… | `02-evidence.csv`、`02-landscape.md` | G2 证据关 |
| S3 方法与设计 | 让假设真的能被检验 | 定判定规则、写降级方案… | `03-design.md` | G3 设计关 |
| S4 产出与论证 | 把证据变成站得住的论证链 | 主张-证据-推理-反驳-回应 | `04-claims.md`、`04-figures/` | G4 论证关 |
| S5 校验与反证 | 自己当最狠的审稿人 | 三角色走查、逐条核引用 | `05-review.md` | G5 校验关 |
| S6 成文与交付 | 符合目标载体规范 | 体例自检、摘要最后写 | `06-final.md` | G6 交付关 |
```

门禁不是口号，是可判定的句子。比如 G2 不是"证据充分"，而是：

> 证据表 ≥15 条；每个核心论断 ≥2 条**独立**来源（同一课题组算 1 条）；一手/二手标注 100% 覆盖；反对性证据 ≥3 条。

判不出来，就等于没有门禁。

---

## 三种规模

| 规模 | 适用 | 阶段 | 证据底线 | 交付形态 |
|---|---|---|---|---|
| `quick` | 课程作业、内部调研、一周出结论 | 4 段 | 8 条 | 5–10 页 |
| `standard` | 期刊投稿、毕业论文、结题报告 | 7 段 | 15 条 | 正式稿件 |
| `deep` | 基金申请、多子问题大课题 | 7 段 + 2 里程碑 | 30 条 | 主稿 + 附件 |

---

## 目录结构

```
research-pipeline/
├── SKILL.md                  技能主文件（触发条件 + 工作流程 + 工具箱）
├── references/
│   ├── stages.md             7 个阶段的动作、产出、错误、工作量占比
│   ├── gates.md              6 个门禁的通过判据与「不过怎么办」
│   ├── templates.md          pipeline.md 与各产物的模板
│   └── antipatterns.md       12 种自欺模式
├── examples/
│   └── example-perovskite-stability.md   一份完整的 standard 级输出
├── scripts/                  工具层（8 个脚本，仅标准库）
│   ├── cli.py                统一入口：plan / scaffold / timeline / audit / lint / evidence / dashboard
│   ├── pipeline_core.py      阶段、门禁、规模的数据与计划生成
│   ├── scaffold.py           生成项目骨架与各阶段空模板
│   ├── timeline.py           按工作量占比把周数切成天
│   ├── audit.py              产物就位体检
│   ├── lint.py               文本级门禁检查（缺小节 / 禁用词 / 编号断裂 / 占位符）
│   ├── evidence.py           证据表质量分析（正反比 / 一手二手 / 重复来源）
│   └── export_html.py        导出单页看板，无外链无脚本
├── tests/
│   └── test_smoke.py         19 个冒烟测试
└── mcp/                      （仅 v2 带）MCP 服务
    ├── server.py             stdio JSON-RPC，6 个工具，只读
    ├── mcp.json.example
    └── README.md
```

工具层是可选的。没有 Python 环境时，skill 靠纯文本照样能跑——agent 自己按模板把文件列出来。有工具时，校验从"看一眼"变成"跑一遍"。

## 工具层

```bash
python scripts/cli.py                                     # 看所有命令
python scripts/cli.py scaffold --topic "研究主题" --level standard --out ./proj
python scripts/cli.py timeline --level standard --weeks 12 --start 2026-12-01
python scripts/cli.py audit   --path ./proj
python scripts/cli.py lint    --path ./proj
python scripts/cli.py evidence --csv ./proj/02-evidence.csv --min 15
python scripts/cli.py dashboard --topic "研究主题" --out board.html
```

`lint` 查的是可判定的东西：缺哪段必填、有没有「显然/众所周知」、图表编号断没断、结论有没有标 `E-01` 这样的证据行号、有没有残留 `TODO`。

`evidence` 会把"证据表有 17 条"这种自我感觉，换成"反面证据 3 条达标、但两个 id 同源，G2 未通过"。

全部工具都是**只读或只写你指定的目录**，不发网络请求，不调外部命令。

---

## 发布包规范

上架要求 `SKILL.md` 的 frontmatter 八个字段齐全：

| 字段 | 本包取值 | 说明 |
|---|---|---|
| `name` | `research-pipeline` | 标识，小写字母与连字符 |
| `display_name` | 研究流水线编排器 | 中文展示名 |
| `display_name_en` | Research Pipeline | 英文展示名 |
| `description` | 见 SKILL.md | 用途 + 触发场景，决定何时被调起 |
| `description_zh` | 见 SKILL.md | 中文简短介绍 |
| `description_en` | 见 SKILL.md | 英文简短介绍 |
| `version` | `1.0.0` | 三段式，更新必须递增 |
| `author` | `yaohanning` | 作者或合作方 |

另附 `examples_zh` / `examples_en`，对应详情页的「试试这样用」。

**zip 结构**：第一层直接是 `SKILL.md`，不套顶层目录。

```
SKILL.md
README.md
LICENSE
CHANGELOG.md
references/
scripts/
tests/
examples/
```

打包前跑一次自检，字段缺了、层级多套了、混进密钥或本机路径，都会在这里被拦住：

```bash
python scripts/validate_package.py --zip dist/research-pipeline-v1.zip
```

## 安装

**WorkBuddy / 兼容 Agent Skills 的平台**：把 `research-pipeline/` 整个目录放进 skills 目录（通常是 `~/.workbuddy/skills/`），或直接上传 zip 包。

**跑工具层**：需要 Python 3.8+，无第三方依赖。

```bash
python scripts/cli.py          # 确认可用
python -m unittest discover -s tests   # 19 个测试应全部通过
```

**接入 MCP**：复制 `mcp/mcp.json.example` 到平台的 MCP 配置里，把路径换成你本机 `mcp/server.py` 的绝对路径。

---

## 用起来是什么样

> **你**：我想研究钙钛矿太阳能电池的稳定性，三个月，投期刊。
>
> **skill**：规模 standard，证据底线 15 条，W1–W12，七段全走。先做 S0。
>
> 三个候选问句：① 湿度循环下晶界密度与降解速率的关系；② 不同封装工艺对 200h 衰减的影响；③ 温度与湿度的交互效应。逐个打分——① 材料可得、可证伪，但"晶界密度"需要先定统计口径；③ 变量可测但需要恒温恒湿箱。
>
> **建议选 ①，但 G0 现在还不能算过**，因为你还没说清"晶界密度"怎么测。先写进 `00-probe.md`，定义下来我再往下走。

这种"敢说没通过"的行为，是这个 skill 的设计意图。一个只会说"计划已就绪"的编排器没有价值。

---

## 边界

**会做**：拆阶段、定产物、设门禁、给风险对冲、体检已有项目的完整性。

**不做**：代写正文、编造文献、给影响因子预测、替你做方法选择。检索、绘图、排版这类具体执行，交给对应能力的工具。

---

## 版本

- `v1.0.0` — 七阶段骨架、六道门禁、三种规模、12 条反模式；9 个标准库脚本（计划生成 / 骨架 / 排期 / 就位体检 / 文本体检 / 证据分析 / 看板导出 / 发布包自检 / 统一入口）；25 个冒烟测试；stdio MCP 服务（6 个只读工具）；按平台要求补齐 frontmatter 与扁平包结构

## 许可

MIT。见 `LICENSE`。

---

## English summary

`research-pipeline` turns a research topic into an executable plan: seven stages, each with concrete actions, a named artifact file, and a **quality gate that must pass before the next stage starts**.

Gates are written to be checkable, not aspirational — "at least 15 evidence rows, each core claim backed by 2 independent sources, first-hand/second-hand labelled" rather than "sufficient evidence".

Three scales: `quick` (4 stages), `standard` (7 stages), `deep` (7 stages + milestones). Ships with a reference on 12 common self-deception patterns and a stdlib-only toolchain:

- `plan` — render the plan document
- `scaffold` — create the project skeleton with artifact templates
- `timeline` — allocate days across stages by workload share
- `audit` — check which artifacts are in place
- `lint` — text-level gate checks (missing sections, banned phrases, figure numbering, placeholders)
- `evidence` — evidence-table quality analysis (support/oppose ratio, duplicate sources)
- `dashboard` — single-page HTML board, no external assets

Plus 19 smoke tests and an optional stdio MCP server exposing six read-only tools.

No network access, no third-party dependencies, Python 3.8+. MIT licensed.
