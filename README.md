# Research Pipeline · 研究流水线编排器

> 不是帮你写论文，是帮你决定**先做什么、做到什么程度算过关**。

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
├── SKILL.md                  技能主文件（触发条件 + 工作流程）
├── references/
│   ├── stages.md             7 个阶段的动作、产出、错误、工作量占比
│   ├── gates.md              6 个门禁的通过判据与「不过怎么办」
│   ├── templates.md          pipeline.md 与各产物的模板
│   └── antipatterns.md       12 种自欺模式
├── examples/
│   └── example-perovskite-stability.md   一份完整的 standard 级输出
├── scripts/                  （v2 才有）本机脚本，仅标准库
│   ├── pipeline_core.py
│   ├── scaffold.py           生成项目骨架
│   └── audit.py              门禁体检
└── mcp/                      （v2 才有）MCP 服务
    ├── server.py             stdio JSON-RPC
    ├── mcp.json.example
    └── README.md
```

`scripts/` 和 `mcp/` 都是**可选增强**。没有它们，skill 靠纯文本照样能跑——agent 自己会按模板把文件列出来。这两层只是把同样的逻辑变成可自动化的工具。

---

## 安装

**WorkBuddy / 兼容 Agent Skills 的平台**：把 `research-pipeline/` 整个目录放进 skills 目录（通常是 `~/.workbuddy/skills/`），或直接上传 zip 包。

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

- `v0.1.0` — 七阶段骨架、六道门禁、三种规模、12 条反模式、脚手架与体检脚本、stdio MCP 服务

## 许可

MIT。见 `LICENSE`。

---

## English summary

`research-pipeline` turns a research topic into an executable plan: seven stages, each with concrete actions, a named artifact file, and a **quality gate that must pass before the next stage starts**.

Gates are written to be checkable, not aspirational — "at least 15 evidence rows, each core claim backed by 2 independent sources, first-hand/second-hand labelled" rather than "sufficient evidence".

Three scales: `quick` (4 stages), `standard` (7 stages), `deep` (7 stages + milestones). Ships with a reference on 12 common self-deception patterns, a scaffolder, an audit script, and an optional stdio MCP server exposing `plan_pipeline` / `list_stages` / `audit_pipeline`.

No network access, no external dependencies beyond the Python standard library. MIT licensed.
