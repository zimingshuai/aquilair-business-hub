# 极米供需平衡专家（xgimi-supply-demand-balancer）v1.1.1

Aquilair 的 WorkBuddy / ZCode **独立单专家**插件包：**本目录即完整包**（目录内容就是运行时
`plugins\cache\<市场>\<插件>\<版本>\` 里的样子），含插件双清单（`.zcode-plugin/` 与 `.codebuddy-plugin/`）、
人设 `agents/xgimi-supply-demand-balancer.md`（宿主无关，frontmatter 补 WorkBuddy 扩展字段）、技能、
`.mcp.json` 与知识库快照。独立专家直接服务用户，无主理人中转。

## 职责

极米 BOM 升级供需平衡域（发版环境 MCP 连接器 `aquilair-mcp-servers`，workspace：极米POC-NEW-Copy，只读 + 确认卡受控执行）：
点检(f1) → 毛需求(f2) → 供应分配(f3) → 替代与采购价目(f4) → 决策推演(f5) 五阶段动作链，
后序只消费本批产物、全链以点检批次串联；f5 推演默认沙箱分支、支持 D1~D6 六方向，对比后受控落地。

| 技能 | 职责 |
| --- | --- |
| `jimi-sdb` | 极米 BOM 升级供需平衡：五阶段全链测算 / 六方向沙箱推演 / 受控执行（交付按技能自有输出规范——数据类图＋表并存、宿主 `show_widget` 手写内联出图，**不挂 `aquilair-data-delivery`**） |

## 只装技能怎么拷

把 `skills/jimi-sdb/` 整目录拷到宿主技能目录（`~/.claude/skills/`、`~/.zcode/skills/` 等），
MCP 网关按仓库根 `.mcp.json` 手动注册。

## 共享内容是副本，要改只能改主本

包内 `.mcp.json` 与 `aquilair-knowledge/` 均为仓库级主本的同步副本
（由 `tools/sync_plugin_assets.py` 维护，`--check` 防漂移）；直接改副本会被下次同步覆盖——
改网关地址去仓库根 `.mcp.json`，改知识快照去仓库根 `aquilair-knowledge/`。
本包技能 `jimi-sdb` 无跨包副本，随本包分发。

## 数据服务

MCP 数据网关连接见包内 `.mcp.json`（统一网关 `aquilair-mcp-servers`，OAuth Bearer 鉴权）。
服务部署在公司内网，首次使用需批准 MCP 连接并完成 OAuth 登录。动作执行唯一通道是 MCP
`actions_run`（带唯一 `trigger_key` 幂等，返回任务号则轮询至完成）——无本地执行脚本、
无 fire HTTP 直调（旧 `scripts/fire_action.py`/`run_plan.py` 已随技能 v2.5.2 退役）。

## 建包背景（v1.0.0 / 2026-11-12）

极米供需平衡域随 xgimi-sdb 技能并入 aquilair-business-hub 0.5.0（以 0.3.9 全量 zip 为基底），
按「一域一独立专家」同日建本包成为第四位域专家；旧独立插件 `xgimi-supply-demand-balance`
（0.3.12 瘦身线）同日废弃删除。头像随业务应用统一（2026-11-12 用户裁决：四专家共用同一头像）。

## 升版记录（v1.1.0 / 2026-11-26）

随技能 jimi-sdb v2.5.2（自然语言模式·MCP 编排版，发版区 0.7.0）同步：技能目录更名
`xgimi-sdb` → `jimi-sdb`、fire HTTP 直调整体退役改 MCP `actions_run`＋轮询、九环节收敛为
五阶段动作链、2×2 四世界推演改为 D1~D6 六方向沙箱推演、workspace 迁至极米POC-NEW-Copy、
交付改为技能自有输出规范（图＋表并存、宿主 widget 内联出图）。

## 结构改造（v1.1.1 / 2026-12-01）

原骨架源 `workbuddy/experts-src/` 与大插件 `plugins/business-hub/` 退役重组：专家包升级为仓库根下的
自包含插件目录（技能、`.mcp.json`、知识快照直接进包），版本随内容变更升至 1.1.1。
