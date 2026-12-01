# 技能改动回传专家（reflow-courier）v1.0.1

Aquilair 的 WorkBuddy / ZCode **独立单专家**插件包：**本目录即完整包**（目录内容就是运行时
`plugins\cache\<市场>\<插件>\<版本>\` 里的样子），含插件双清单（`.zcode-plugin/` 与 `.codebuddy-plugin/`）、
人设 `agents/reflow-courier.md`（宿主无关，frontmatter 补 WorkBuddy 扩展字段）、技能与知识库快照。
独立专家直接服务用户，无主理人中转。

## 职责

服务不用 Git、只在 WorkBuddy 里用自然语言对话的同事：他们直接修改本机 Aquilair 专家的技能副本
（SKILL.md / references / scripts），改动只存在于本机——**升级专家会覆盖本地改动**。本专家在升级前
把改动收集打包成回流 zip，由用户通过飞书发给维护者 字帅 合入。

| 技能 | 职责 |
| --- | --- |
| `aquilair-reflow` | 技能改动回传：运行技能自带脚本 `collect_skill_changes.py` 收集本机专家技能文件并打包回流 zip（manifest sha256 指纹清单 + payload 全量文件），只读收集、不改动技能内容 |

## 只装技能怎么拷

把 `skills/aquilair-reflow/` 整目录拷到宿主技能目录（`~/.claude/skills/`、`~/.zcode/skills/` 等）。
本专家不依赖 MCP 数据网关，无需 `.mcp.json`。

## 共享内容是副本，要改只能改主本

包内 `aquilair-knowledge/` 是仓库根主本的同步副本（由 `tools/sync_plugin_assets.py` 维护，
`--check` 防漂移）；直接改副本会被下次同步覆盖，要改去仓库根 `aquilair-knowledge/`。
本包技能 `aquilair-reflow` 无跨包副本，随本包分发。本包**不带 `.mcp.json`**——收集脚本为
单文件纯标准库、纯本地离线运行，无 MCP 依赖、无联网行为。

## 使用方式

对专家说一句话即可触发，例如：「我改了专家的技能内容，帮我把改动打包发回给字帅」。
专家先向你确认并提示时序纪律，然后运行技能自带脚本（同事机无需装 Python，用 WorkBuddy 自带解释器），
把控制台 `====打包完成====` 后的 zip **完整路径**告诉你；你把该 zip 通过飞书发给 **字帅** 即可。

## 升级前时序纪律（必读）

收集之后、维护者合入之前，**不要升级专家**——升级会覆盖本地改动。请先把 zip 发给 字帅，
等其合入并随下一版专家包发回后，再升级专家即可获得改动。

## 输出位置

默认输出到当前用户桌面（`skill-changes-日期时间.zip`）；想换位置时说一句「打包到我的文档目录」，
专家会加 `--out <目录>` 指定。

## 结构改造（v1.0.1 / 2026-12-01）

原骨架源 `workbuddy/experts-src/` 与大插件 `plugins/business-hub/` 退役重组：专家包升级为仓库根下的
自包含插件目录（技能、知识快照直接进包，不再统一携带 `.mcp.json`），版本随内容变更升至 1.0.1。
