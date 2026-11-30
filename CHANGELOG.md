# 变更记录

## v1.0.0 — 2026-11-30

首个上架版本。按平台对技能包的格式要求完成整改。

**格式整改**
- `SKILL.md` frontmatter 补齐八个必填字段：`name`、`display_name`、`display_name_en`、`description`、`description_zh`、`description_en`、`version`、`author`
- 增加 `examples_zh` / `examples_en`，用于详情页「试试这样用」
- 发布包改为扁平结构：zip 第一层直接是 `SKILL.md`，不再套一层目录
- 新增 `scripts/validate_package.py`，打包前自检字段、层级、密钥、本机路径、夸大用语

**Skill 内核**
- 七阶段流水线：命题诊断 → 范围与假设 → 证据地图 → 方法与设计 → 产出与论证 → 校验与反证 → 成文与交付
- 六道门禁（G0–G6），每条判据均可数值化或可指认
- 三种规模：quick / standard / deep
- 12 种自欺模式清单，供校验阶段逐条过
- 一份 standard 级完整示例

**工具层（9 个脚本，仅标准库）**
- `cli.py` 统一入口：plan / stages / scaffold / audit / lint / evidence / timeline / dashboard
- `pipeline_core.py` 阶段、门禁、规模数据与计划生成，含按占比分配天数的排期算法（最大余额法，保证天数之和等于总天数）
- `scaffold.py` 生成项目骨架与各阶段空模板
- `timeline.py` 排期表输出
- `audit.py` 产物就位体检（存在性、体积、CSV 记录数）
- `lint.py` 文本级门禁检查：必填小节缺失、禁用表述、图表编号断裂、结论缺证据行号、残留占位符
- `evidence.py` 证据表质量分析：条数、支持/反对分布、一手二手比例、重复来源、字段完整性
- `export_html.py` 单页 HTML 看板，无 JS、无外链，可打印
- `validate_package.py` 发布包自检

**测试**
- `tests/test_smoke.py` 25 个用例，覆盖计划生成、排期守恒、体检、lint 规则、证据分析、HTML 转义、frontmatter 合规

**MCP 层（v2 包）**
- `mcp/server.py` stdio JSON-RPC 服务，协议 2024-11-05
- 六个工具：`plan_pipeline` / `list_stages` / `build_timeline` / `lint_artifact` / `analyze_evidence` / `audit_pipeline`
- 全部只读，不写文件、不联网、不执行外部命令

**发布包**
- `v1` = skill + 工具层（首投）
- `v2` = v1 + MCP 服务层
- `--plain` 可生成无任何可执行文件的降级包，仅在 v1/v2 被拒时使用

**已知限制**
- 门禁只做文件级、规模级与文本模式级检查，不做语义判断
- `lint` 的必填小节是按关键词匹配，措辞改写后可能漏检
- 计划中的「限定条件」「变量」等字段仍是模板占位，需使用者填写
- 未提供英文版正文，仅 README 有英文摘要
