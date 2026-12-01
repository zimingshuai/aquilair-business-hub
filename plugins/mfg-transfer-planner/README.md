# 多工厂调拨专家（mfg-transfer-planner）v1.3.1

Aquilair 的 WorkBuddy / ZCode **独立单专家**插件包：**本目录即完整包**（目录内容就是运行时
`plugins\cache\<市场>\<插件>\<版本>\` 里的样子），含插件双清单（`.zcode-plugin/` 与 `.codebuddy-plugin/`）、
人设 `agents/mfg-transfer-planner.md`（宿主无关，frontmatter 补 WorkBuddy 扩展字段）、技能、
`.mcp.json` 与知识库快照。独立专家直接服务用户，无主理人中转。

## 职责

制造调拨域（MCP 网关 `aquilair-mcp-servers` 的 mfg 本体项目，只读 + 确认卡受控执行）：
缺货响应 → 可调出物料匹配 → 方案生成与评估（总成本 / 运输天数 / 满足率）→ 沙箱分支 What-if 推演 → 确认后受控执行。

| 技能 | 职责 |
| --- | --- |
| `mfg-transfer-allocation` | 制造调拨域：方案 / 评估 / 沙箱推演 / 受控执行 |
| `aquilair-data-delivery` | 数据交付可视化规范：配图铁律 / 复杂度两档落档（**共享技能副本**，主本在仓库 `plugins/aquilair-data-delivery/` 插件目录） |

## 只装技能怎么拷

把 `skills/mfg-transfer-allocation/`（及需要时 `skills/aquilair-data-delivery/`）整目录拷到宿主技能目录
（`~/.claude/skills/`、`~/.zcode/skills/` 等），MCP 网关按仓库根 `.mcp.json` 手动注册。

## 共享内容是副本，要改只能改主本

包内 `skills/aquilair-data-delivery/`、`.mcp.json` 与 `aquilair-knowledge/` 均为仓库级主本的同步副本
（由 `tools/sync_plugin_assets.py` 维护，`--check` 防漂移）；直接改副本会被下次同步覆盖——
改技能去 `plugins/aquilair-data-delivery/` 插件目录，改网关地址去仓库根 `.mcp.json`，改知识快照去仓库根 `aquilair-knowledge/`。

## 数据服务

MCP 数据网关连接见包内 `.mcp.json`（统一网关 `aquilair-mcp-servers`，OAuth Bearer 鉴权）。
服务部署在公司内网，首次使用需批准 MCP 连接并完成 OAuth 登录；技能首用可跑技能目录下 `scripts/fetch_meta.py` 预取元数据（非必需）。

## 改造背景（v1.0.0 / 2026-11-10）

供应链专家团（aquilair-supply-chain-team）退役：三域（餐饮库存 / 制造调拨 / 新品上市）为互不关联的独立本体项目，
按「一域一独立专家」拆为三个包，砍掉主理人四段中转。本包即其中制造调拨域专家；旧团队包文件与历史缓存保留备查。

## 结构改造（v1.3.1 / 2026-12-01）

原骨架源 `workbuddy/experts-src/` 与大插件 `plugins/business-hub/` 退役重组：专家包升级为仓库根下的
自包含插件目录（技能、`.mcp.json`、知识快照直接进包），版本随内容变更升至 1.3.1。
