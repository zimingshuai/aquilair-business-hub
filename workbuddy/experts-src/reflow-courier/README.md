# 技能改动回传专家（reflow-courier）v1.0.0

源自 [aquilair-business-hub](https://github.com/zimingshuai/aquilair-business-hub) 的 WorkBuddy **独立单专家**包：
正文取上游宿主无关 origin（`plugins/business-hub/agents/reflow-courier.md`），本包仅补 WorkBuddy 适配层
（displayName / profession / maxTurns / skills）。独立专家直接服务用户，无主理人中转。

## 职责

服务不用 Git、只在 WorkBuddy 里用自然语言对话的同事：他们直接修改本机 Aquilair 专家的技能副本
（SKILL.md / references / scripts），改动只存在于本机——**升级专家会覆盖本地改动**。本专家在升级前
把改动收集打包成回流 zip，由用户通过飞书发给维护者 字帅 合入。

| 技能 | 职责 |
| --- | --- |
| `aquilair-reflow` | 技能改动回传：运行技能自带脚本 `collect_skill_changes.py` 收集本机专家技能文件并打包回流 zip（manifest sha256 指纹清单 + payload 全量文件），只读收集、不改动技能内容 |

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

## 关于包内 `.mcp.json` 与知识快照

包根 `.mcp.json` 与 `aquilair-knowledge/` 目录是 hub 打包统一携带的分发约定（所有专家包同款），
**本专家不使用**——收集脚本为单文件纯标准库、纯本地离线运行，无 MCP 依赖、无联网行为；
两份资产保留不影响使用。
