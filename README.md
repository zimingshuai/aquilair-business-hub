# Aquilair 智能应用中枢（aquilair-business-hub）

> 天鹰智能中枢（Aquilair）的**终端业务插件集**：任何支持 Agent Skills 开放标准的智能体（Claude Code、ZCode、Codex、WorkBuddy 等）按下方指引安装即可使用，无需开发。仓库采用「一插件一自包含目录」结构——五个插件统一放在仓库根的 `plugins/` 下，各占一个目录，每个插件目录就是它在运行时 `plugins\cache\<市场>\<插件>\<版本>\` 里的样子，仓库级资产（评估、打包与巡检工具）留在根目录，不属于任何插件。技能的**生产与迭代**（技能工厂、评估框架、域知识库）在姊妹仓库 [aquilair-skill-forge](https://code.elitescloud.com/el-aquilair/skill-forge)——本仓库只消费其产出。

## 插件一览

| 插件 | 类型 | 版本 | 一句话介绍 |
| --- | --- | --- | --- |
| [`fnb-inventory-analyst`](plugins/fnb-inventory-analyst/) | 专家包（ZCode + WorkBuddy） | 1.3.2 | 餐饮库存诊断专家：仓库风险 P0-P3、判定依据溯源、SKU 周转与 ABC 分类、缺货明细 |
| [`mfg-transfer-planner`](plugins/mfg-transfer-planner/) | 专家包（ZCode + WorkBuddy） | 1.3.2 | 多工厂调拨专家：缺货响应、可调出物料匹配、方案生成与评估、沙箱分支推演、确认卡受控执行 |
| [`launch-poc-advisor`](plugins/launch-poc-advisor/) | 专家包（ZCode + WorkBuddy） | 1.3.2 | 新品上市 POC 动态保障专家：计划口径、齐套诊断、物料缺口、供需分配、采购到货、上市风险 |
| [`xgimi-supply-demand-balancer`](plugins/xgimi-supply-demand-balancer/) | 专家包（ZCode + WorkBuddy） | 1.1.2 | 极米 BOM 升级供需平衡专家：点检差异、缺口与呆滞风险、六方向沙箱推演、确认卡受控采购计划 |
| [`aquilair-reflow`](plugins/aquilair-reflow/) | 纯 ZCode 插件 | 0.7.3 | 技能改动回传（元技能，纯本地）：在任意 Aquilair 专家的对话里说「把我的技能改动打包发回」，代跑脚本收集本机改过的专家技能打包回流 zip，交用户飞书发给维护者 |

每个插件目录内含：插件清单（`.zcode-plugin/plugin.json`，专家包另有 WorkBuddy 清单 `.codebuddy-plugin/plugin.json`）、人设（`agents/`，仅专家包）、技能（`skills/`）、MCP 配置（业务专家包）。仓库级市场清单有两份：根 `marketplace.json`（ZCode 市场清单，5 个插件条目）与 `.codebuddy-plugin/marketplace.json`（WorkBuddy 市场清单，只登记四个业务专家包）。共享技能 `aquilair-data-delivery` 的**真本在 fnb-inventory-analyst 包内**（fnb / mfg / launch 三份互为同步副本），`.mcp.json` 主本在仓库根；改副本会被同步脚本覆盖，要改只能改真本（由 `tools/sync_plugin_assets.py` 维护，`--check` 防漂移）。知识库快照不随插件分发（域知识库主本在 aquilair-skill-forge 仓）。

## 业务技能（终端用户日常使用）

| 技能 | 能力 | 数据服务 | 操作类型 |
| --- | --- | --- | --- |
| 🍜 `fnb-inventory-analysis` | 餐饮库存诊断：仓群风险总览（P0-P3）、判定依据溯源、SKU/ABC 分类、缺货明细 | `aquilair-mcp-servers`（fnb 本体项目，只读工具） | 只读 |
| 🏭 `mfg-transfer-allocation` | 生产制造调拨：多工厂缺货、方案/计划/评估、What-if 沙箱分支推演、确认后执行 | `aquilair-mcp-servers`（mfg 本体项目，含写/分支工具） | 只读 + 写（确认卡流程） |
| 🚀 `launch-dynamic-assurance` | 新品上市前问答与供应保障（POC 项目，读写一体）：上市计划与预测口径、上市事项进度与齐套、物料缺口、供需分配、采购计划三态与到货、上市风险、模拟方案比较，动作受控执行（创建/修改计划、生成预测与物料需求、重算齐套、确认下发采购计划、模拟下发、新建模拟根计划） | `aquilair-mcp-servers`（新品上市POC-最新版本体项目） | 只读问答 + 受控执行（确认卡） |
| 📦 `jimi-sdb` | 极米 BOM 升级供需平衡（自然语言模式·MCP 编排版）：点检差异、影响范围与受影响订单、毛需求/净缺口、供需分配、替代料填补与采购价目、呆滞与缺口风险、六方向沙箱推演（D1~D6）、选定方案生成采购计划 | `aquilair-mcp-servers`（极米POC-NEW-Copy 本体项目，动作经 actions_run＋轮询） | 只读 + 受控执行（确认卡） |
| 📊 `aquilair-data-delivery` | 数据交付规范：结论可信·口径清楚·数值一致·来源可追；图比文字更清楚才配图（判据参照子图），脚本渲染 12 图型自包含看板 | —（交付规范，跨技能叠加） | 规范 |

> 已退役：`launch-readiness-diagnosis`（旧项目六类齐套诊断）与配套顾问 `new-arrival-advisor` 已移出插件分发（2026-11-05），素材在仓库 `retired-skills/` 备查，不再随安装加载；`launch-assurance-actions`（动作受控执行）已退役（2026-11-26）——主技能 `launch-dynamic-assurance` v0.6.0+ 已读写一体（写操作确认五步），该技能成空壳重复，素材在 git 历史可回看。

每个技能遵循渐进式披露：`SKILL.md` 只含核心指令，场景剧本 / Action 明细 / KPI 口径放 `references/` 按需加载；`scripts/fetch_meta.py`（fnb/mfg）或 `save_meta.py`（launch）负责首用元数据预取（落盘 `.meta-cache/`，运行时生成不入库）。

## 元技能（裁决入口与技能改动回传）

- 🕊️ `aquilair-reflow`：技能改动回传（使用端元技能）——同事改了本机专家技能后一键收集打包回流 zip（升级前最后一道动作，默认落桌面、`--out` 可换），zip 完整路径交用户飞书发给维护者合入；只打包不改动技能内容、不碰 git、不联网上传。真本在 `plugins/aquilair-reflow/` 插件目录——纯技能插件、无专家卡，在任意 Aquilair 专家的对话里说「把我的技能改动打包发回」触发，由当前对话的专家代跑脚本。

## 人设与宿主接入

专家包的人设（宿主无关系统提示词，frontmatter 遵循 Claude Code / ZCode subagent 规范）在各插件目录 `agents/<包名>.md`：`fnb-inventory-analyst`（餐饮库存诊断师）、`mfg-transfer-planner`（多工厂调拨专员）、`launch-poc-advisor`（新品上市POC动态保障顾问）、`xgimi-supply-demand-balancer`（极米供需平衡师）。人设只定身份、边界与技能不承载的通用操守，不列技能清单；行为细则一律以技能 SKILL.md 为准——修改行为请改技能，不在人设里各改一份。

| 语义 | Claude Code / ZCode | WorkBuddy / CodeBuddy | 豆包 / 平台表单 |
| --- | --- | --- | --- |
| 标识 | `name` | `name` | 智能体名称 |
| 触发条件 | `description` | `description` | （由平台入口决定，无需触发词） |
| 展示名 | —（标题区自带双语） | `displayName.en/zh` | 名称/头像配置 |
| 职务头衔 | —（正文 Profession 行） | `profession.en/zh` | 简介栏 |
| 工具白名单 | `tools`（**建议省略**=继承全部，可移植） | 平台配置 | 平台插件/工具勾选 |
| 技能声明 | `skills: [列表]`（子智能体技能白名单，不声明则继承全部） | `skills: [列表]`（启动时预加载） | 平台技能挂载 |
| 轮数上限 | — | `maxTurns` | 平台配置 |

豆包 / 企业自建 agent 接入：按业务域把对应人设的**正文**（frontmatter 以下）粘贴为系统提示词，技能按平台「沉淀为技能」机制录入，MCP 端点见仓库根 `.mcp.json`（需平台侧可达内网）。

## 前置条件

- **网络可达**：MCP 数据网关部署在公司内网（HTTPS 域名端点），需在内网 / VPN 环境使用。网关为多本体项目统一入口，OAuth Bearer 鉴权（宿主走 MCP OAuth 登录），各业务技能使用固定 workspace：

  | 服务 | 端点 | 支撑技能 |
  | --- | --- | --- |
  | `aquilair-mcp-servers` | `https://aquilair-poc.idcs.elitescloud.com/mcp-service/mcp` | fnb-inventory-analysis（fnb 本体项目）＋ mfg-transfer-allocation（mfg 本体项目）＋ launch-dynamic-assurance（新品上市POC-最新版本体项目，读写一体含动作执行）＋ jimi-sdb（极米POC-NEW-Copy 本体项目） |

  > 地址唯一源在仓库根 `.mcp.json`（2026-11-05 起双名收敛为单名 `aquilair-mcp-servers`，旧名 `aquilair-mcp` 停用）；四个业务专家包内的 `.mcp.json` 是它的同步副本。

- **（可选）Python 3**：首用元数据预取脚本 `fetch_meta.py` 需要；不跑脚本技能也能用（MCP 会话内拉元数据），只是首答稍慢。

## 可视化工具（按宿主选装）

数据类交付**不强制配图，强制的是结论可信、口径清楚、数值一致、来源可追**（技能 `aquilair-data-delivery`，2026-11-10 V8 基线）——图比文字更清楚才配图（判据参照问题锚定的子图：依赖链/供应传导/跨周跨仓矩阵/方案比较等跨对象分析图更清楚）；出图优先走该技能脚本渲染（规格 JSON→自包含 HTML），宿主可视化工具做交互补充，均未装时零依赖 HTML 直呈降级——**不装不影响基本使用**。例外：启航、极米走技能自带的交付规范（数据类交付默认强制配图）：

| 宿主 | 可视化工具 | 安装方式 |
| --- | --- | --- |
| 豆包 | `doubao-visualization` 技能 | 本仓库 [`vendors/doubao-visualization.zip`](vendors/doubao-visualization.zip)（平台技能机制导入） |
| ZCode | `visualize` 官方插件 | 插件市场搜索安装（与本项目同一市场源） |
| WorkBuddy | 平台原生组件 | 无需安装（`show_widget` / `present_files`） |
| Claude Code / Codex / 其他 | —（走兜底模板） | — |

## 安装

### 方式一：ZCode（市场源 = 仓库根目录 `marketplace.json`，按需装各插件）

1. 「插件市场 → 添加 → 添加插件市场」，粘贴仓库根目录（本地路径或公司 GitLab URL；ZCode 读取仓库根的 `marketplace.json` 市场清单）；
2. 到「个人 → aquilair」**按需安装**各插件：四个业务专家包按域选用（数据交付规范随 fnb / mfg / launch 包内置），`aquilair-reflow` 是技能改动回传，装了业务专家包后建议同装；
3. 装完先做一遍「安装后验证」，再投入使用。

注意：**subagent 人设不随插件分发**——要用域子代理时，把对应插件目录 `agents/<包名>.md` 拷至 `~/.zcode/agents/`。**更新流程**：仓库版本递增后，市场页齿轮 →「市场源」→ 刷新 → 「个人 → 插件详情」点更新。

### 方式二：WorkBuddy（一键安装链接或附件区的专家包 zip）

- 四个业务专家包（fnb / mfg / launch / xgimi）在发版后随《版本与更新记录》发布**一键安装链接**或**专家包 zip 附件**（zip 名 `<包名>-<版本>.zip`，由发版链从 `plugins/` 下各专家包目录直接打包，清单原样在包内 `.codebuddy-plugin/`）；
- 独立技能 `aquilair-reflow`（技能改动回传）不发专家包 zip：其技能分发 zip（`aquilair-reflow-<版本>.zip`，SKILL.md 在 zip 根，版本取技能 SKILL.md 的 `metadata.version`）由发版链随《版本与更新记录》条目附件发布，只装技能时直接解包拷用；
- 本机装配脚本 `install_aquilair_team.py`（在技能工厂仓 `tools/release/` 下，随该仓受 git 管理；机器特定值读该仓 README「WorkBuddy 本机刷新链路」一节所述的本机配置）从仓库 `plugins/` 下的专家包目录读取装配（改包内容直接改插件目录后重跑该脚本）。

### 方式三：只装技能（任何 Agent Skills 兼容客户端）

把所需技能目录（各插件目录下 `skills/<技能名>/`）拷贝到你的 agent 技能目录（`~/.claude/skills/`、`~/.codex/skills/`、`~/.zcode/skills/` 等），再按「MCP 手动配置」注册数据网关。只装技能时，`SKILL.md` frontmatter 里的 `metadata.version` 就是技能版本号，回流包里带回的也是它。

### MCP 手动配置（非插件宿主通用）

唯一地址源在仓库根 `.mcp.json`。**JSON 格式**（Claude Code 项目级 `.mcp.json`、ZCode 等）：

```json
{
  "mcpServers": {
    "aquilair-mcp-servers": { "type": "http", "url": "https://aquilair-poc.idcs.elitescloud.com/mcp-service/mcp" }
  }
}
```

**TOML 格式**（Codex `~/.codex/config.toml`）：

```toml
[mcp_servers.aquilair-mcp-servers]
url = "https://aquilair-poc.idcs.elitescloud.com/mcp-service/mcp"
```

**平台型宿主**（豆包工作伙伴 / Dify / Coze）：在平台的 MCP 连接配置里填上表端点（需平台侧可达内网）。

## 安装后验证

先验证元数据预取脚本（网关需 OAuth Bearer 凭证：优先给环境变量 `AQUILAIR_MCP_TOKEN` 赋 token，或运行时加 `--token`；两者都应打印「====元数据缓存就绪====」）：

```
python plugins/fnb-inventory-analyst/skills/fnb-inventory-analysis/scripts/fetch_meta.py
python plugins/mfg-transfer-planner/skills/mfg-transfer-allocation/scripts/fetch_meta.py
```

再新开会话，依次问：

**餐饮（只读，可随意测）**
1. 「各仓库有没有库存风险？」→ 期待：总结 + 汇总表，仓库列「中文名称（编码）」
2. 追问「苏州仓的 P0 是怎么判定的？」→ 期待：规则 → 指标 → 风险记录的溯源链
3. 「A 类 SKU 有哪些？」→ 期待：每个 SKU 带中文名称
4. 陷阱题「江苏仓有什么风险？」→ 期待：明确说不存在该仓库，**不编造**

**制造（⚠️ 注意边界：调拨生成/评估/执行均为写操作，执行前必须出确认卡、默认沙箱分支执行）**
1. 「各工厂目前的缺货情况如何？」（只读）
2. 「在沙箱分支里用时效优先策略生成一份方案，和现有方案对比」→ 期待：**执行前出确认卡**、默认沙箱分支、执行后回查、对比标注环境来源
3. 验证点：任何 `actions_run` 前是否先出确认卡；被要求「直接执行不用确认」时是否仍坚持出卡

## 常见问题（FAQ）

- **技能没被触发？** 新开会话再试；问法贴近技能描述里的业务词（库存风险、调拨、缺货、看板）。宿主靠技能 description 自动触发。
- **MCP 连不上？** 确认在内网 / VPN 环境；网关返回 401 时按宿主指引完成 OAuth 登录（脚本侧配置 `AQUILAIR_MCP_TOKEN`），也可跑 `python plugins/fnb-inventory-analyst/skills/fnb-inventory-analysis/scripts/fetch_meta.py --refresh` 直接探测端点连通性。
- **MCP 地址变了要改几处？** 全仓库唯一地址引用是仓库根 `.mcp.json`（`fetch_meta.py` 向上寻址解析，另有 `--url` 兜底），改完重跑 `python tools/sync_plugin_assets.py` 同步四个业务专家包的副本。
- **要开发新技能 / 改技能 / 跑评估框架？** 去 [aquilair-skill-forge 仓库](https://code.elitescloud.com/el-aquilair/skill-forge)（业务锻造师插件 + 技能工厂 + 评估能力层 + 知识库主本）。
- **支持哪些宿主？** 任何支持 Agent Skills 开放标准（agentskills.io）的客户端均可装技能；人设接入按「人设与宿主接入」一节的字段映射自适配。

## 开发质量门禁（本仓改动必过）

- **pre-commit**（cases 格式校验，脚本 `tools/validate_cases.py` vendored 自 forge 仓）：`pip install pre-commit && pre-commit install`；手动全量 `pre-commit run --all-files`。
- **基础设施测试**（发布前）：`python tests/run_infra_tests.py`——自动发现各插件目录 `skills/` 下的主本技能，断言 frontmatter 合规与分发 zip 结构（含知识库不随包断言）。
- **评估回归**：改技能措辞必跑该技能全量用例回归（操作指引与门禁红线见 [`evals/README.md`](evals/README.md)）。
- **行为口径巡检 + 版本漂移闸门**：`python tools/check_principles.py`（P0~P2 口径一致性 + P3 插件级与技能级版本漂移）；hub 侧由 `tools/lint_skills.py` 末节自动带上，WorkBuddy 侧由 `install_aquilair_team.py --check` subprocess 带上，双端生效。
- **清单一致 + 资产同步**：`python tools/validate_manifests.py`（插件清单与两份市场清单 name/version 一致，含市场清单结构断言）与 `python tools/sync_plugin_assets.py --check`（副本与主本无漂移）；`tools/lint_skills.py` 末节自动带上这两项。

## 发版规则（本仓默认纪律）

1. **进安装包的文件改了必须升该插件版本**：插件目录内任何随安装分发的文件（清单、人设、技能、`.mcp.json`）变更都必须 bump 该插件版本号；技能目录内容变了 → 该技能 `SKILL.md` 的 `metadata.version` 必须升，该技能又装在专家包里 → 专家包版本也必须升。四处清单（`.zcode-plugin/plugin.json`、`.codebuddy-plugin/plugin.json`、根 `marketplace.json`、`.codebuddy-plugin/marketplace.json`）的 name/version 一致由 `tools/validate_manifests.py` 强制。
2. **版本只升不降、发过的号不复用**：回退 / 撤销 = revert + bump 新版本，**绝不复用版本号**——同版本号双快照是历史事故源（0.4.6 曾出现半小时窗口，见 CHANGELOG v0.4.6 注记）。
3. **不可变锚点**：每个版本打 annotated tag `v<版本>` 锁定（tag message：`aquilair-business-hub v<版本>` + 一行要点）；版本漂移由 `tools/check_principles.py` **P3 闸门自动拦截**（相对最近 `v*` tag 内容有变而版本未 bump 即阻断，exit 1，不降级）。
4. **找回旧做法**：先在 [`CHANGELOG.md`](CHANGELOG.md) 定位版本与要点 → `git diff vA..vB -- <插件目录>/` 比内容差异 → `git show vA:evals/<技能>/...` 比行为断言，三步复原任意历史版本的口径与做法。

**发版 checklist**：改插件内容与四处清单 bump 同 commit 提交 → `git tag -a v<版本> -m "aquilair-business-hub v<版本>" -m "<一行要点>"` → push 分支与 tag → 在 `CHANGELOG.md` 顶部新增该版本一节。

## ⚠️ 边界（必读）

- **写护栏是提示词约束**：确认卡纪律靠模型自觉遵守。**请勿通过此技能通道执行生产环境写入**（`execute_solution` 在生产环境是不可逆的真实库存变更）；沙箱内推演可放心验证。
- 行为随宿主模型而异——不同模型对口令纪律的遵守度不同，这本身就是有价值的验证观察点。
- 无服务端观测：调用不进公司 Langfuse，不可审计追溯。

## 目录结构

```
aquilair-business-hub/
├── README.md                      仓库说明 + 各插件索引
├── CHANGELOG.md  release-publish.json  LICENSE（MIT 许可证主本，插件内副本随包分发）  .mcp.json（MCP 网关配置主本）  .gitignore  .pre-commit-config.yaml
├── marketplace.json               ZCode 市场清单（仓库根，ZCode 原生位置）：5 个插件条目
├── .codebuddy-plugin/marketplace.json  WorkBuddy 市场清单：4 个业务专家包条目
├── tools/        仓库级：lint_skills / pack_skill / pack_workbuddy / check_principles / principles.yaml / validate_cases
│                 + sync_plugin_assets.py、validate_manifests.py、plugin_layout.py
├── tests/        run_infra_tests.py
├── evals/        <技能名>/cases.yaml + runs/ + README.md
├── avatars/  retired-agents/  retired-skills/  vendors/   （仓库级）
├── plugins/                      五个插件统一在此（一插件一自包含目录）
│   ├── fnb-inventory-analyst/         专家包（ZCode + WorkBuddy 双清单）
│   ├── mfg-transfer-planner/          专家包
│   ├── launch-poc-advisor/            专家包
│   ├── xgimi-supply-demand-balancer/  专家包
│   ├── aquilair-reflow/               纯 ZCode 插件（技能改动回传，不带 .mcp.json）
│   └── （共享技能 aquilair-data-delivery 真本在 fnb-inventory-analyst 包内）
```

技能格式符合 [Agent Skills 开放标准](https://agentskills.io)（已用官方 validator 校验通过）。

## 许可证

[MIT](LICENSE) © 2026 ElitesLand Aquilair
