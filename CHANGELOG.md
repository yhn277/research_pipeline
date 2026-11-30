# 变更记录

## v0.1.0 — 2026-11-30

首个版本。

**Skill 内核**
- 七阶段流水线：命题诊断 → 范围与假设 → 证据地图 → 方法与设计 → 产出与论证 → 校验与反证 → 成文与交付
- 六道门禁（G0–G6），每条判据均可数值化或可指认
- 三种规模：quick / standard / deep
- 12 种自欺模式清单，供校验阶段逐条过
- 一份 standard 级完整示例

**工具层**
- `scripts/pipeline_core.py` 共享数据与计划生成
- `scripts/scaffold.py` 生成项目骨架与产物模板
- `scripts/audit.py` 按阶段体检产物就位情况

**MCP 层**
- `mcp/server.py` stdio JSON-RPC 服务，协议 2024-11-05
- 工具：`plan_pipeline` / `list_stages` / `audit_pipeline`
- 仅标准库，不联网

**已知限制**
- 门禁只做文件级与规模级检查（存在、体积、记录条数），不做语义判断
- 计划中的「限定条件」「变量」等字段仍是模板占位，需使用者填写
- 未提供英文版正文，仅 README 有英文摘要
