# 更新日志（CHANGELOG）

> 维护规则：**每发版一节、倒序排列**；版本号 / 日期 / 要点三要素，日期取版本锚点 commit 的提交时间。
> 每版本内容以 git tag `v<版本>` 为不可变锚点（`git show v<版本>` 可回看全量内容）；
> 发版三条规则（版本号不可变 / 只进不退 / 找回旧做法）见 [README.md 发版规则](README.md#发版规则本仓默认纪律)。
> 自 v0.4.6 起版本漂移由 `tools/check_principles.py` P3 闸门自动拦截（内容变更必 bump，两处清单同步）。
> 本文件变更不触发 P3（检测范围仅 `plugins/`）。

## push/2026-12-03.4（2026-12-03 17:04）｜1 commits
- `01779c5` chore(release): 发版 v0.7.4——版本节+发版 tag
> 要点：发版 v0.7.4 版本节入库

## v0.7.4（2026-12-03）｜发版 tag `v0.7.4`
插件归入 plugins 目录各占一个自包含目录（现为四个业务专家包与纯技能 aquilair-reflow），四包升号 1.3.2 与 1.1.2；四个专家人设瘦身为薄壳——人设独有的行为条款迁入技能，缺货响应场景与 compatibility 补齐；归鸿改为纯技能，数据交付与路由插件退役；知识库快照全部退役；两宿主市场清单补齐，许可证统一 MIT 随包分发；新增两级版本号闸门；jimi-sdb 升 2.5.3、launch-dynamic-assurance 升 0.3.2

## push/2026-12-03.3（2026-12-03 16:44）｜2 commits
- `b166413` Merge branch 'chore/bump-skill-versions' into main（jimi-sdb 升 2.5.3 与 launch-dynamic-assurance 升 0.3.2）
- `08537c5` chore(skills): jimi-sdb 升 2.5.3、launch-dynamic-assurance 升 0.3.2——人设条款迁入后内容已变，按两级版本号纪律升号#0
> 要点：两个技能升号：jimi-sdb 2.5.3、launch-dynamic-assurance 0.3.2——人设条款迁入后内容已变，按两级版本号纪律升号

## push/2026-12-03.2（2026-12-03 16:10）｜2 commits
- `7961d75` Merge branch 'docs/release-installer-path' into main（本机装配脚本的路径改为指向技能工厂仓）
- `50283e5` chore(docs): 本机装配脚本的路径改为指向技能工厂仓的 tools 下 release 目录#0
> 要点：本机装配脚本的路径改为指向技能工厂仓（README 安装说明一处）

## push/2026-12-03.1（2026-12-03 14:53）｜11 commits
- `b3f450d` Merge branch 'feat/two-host-marketplaces' into main（两宿主插件结构规范落地——市场清单按宿主落位、许可证 MIT、四个专家人设薄壳化与行为条款迁入技能）
- `bcb1de6` refactor(plugin): 四个专家人设删除挂载技能表并更新宿主接入说明#0
- `9ea6cf4` refactor(plugin): 四个专家人设瘦身为薄壳——只留身份、边界与通用操守#0
- `1720031` refactor(lint): 口径巡检影响面由人设改指技能并更新人设与挂载技能的宿主说明#0
- `a19aaa9` fix(skills): 人设独有的行为条款迁入技能——缺货响应场景、读侧实体不存在护栏、网络前提与兼容性声明#0
- `ec44278` chore(lint): 巡检注释的题型口径对齐六类#0
- `1a29e0d` chore(license): 许可证统一为 MIT——清单字段、技能声明与许可证文件随包分发#0
- `621f87f` fix(manifest): WorkBuddy 市场条目 strict 断言补严——须显式为 true，不再只查字段存在#0
- `12ffbe2` chore(docs): 目录结构与清单表述按两份市场清单现状更新——四处清单与安装路径#0
- `b42032c` feat(manifest): 市场清单按宿主落位——根 marketplace.json 补齐五条目字段；新增 codebuddy 市场清单与两市场结构断言#0
- `20c1c49` chore(docs): 修正插件数量与版本号——五个插件、1.3.2 与 1.1.2，目录图同步#0
> 要点：两宿主插件结构规范落地：根 ZCode 市场清单补齐五条目字段、新增 WorkBuddy 市场清单与两市场结构断言；许可证统一 MIT 并随包分发；四个专家人设瘦身为薄壳——人设独有的行为条款迁入技能、缺货响应场景与 compatibility 补齐、口径巡检影响面改指技能、删除挂载技能表只留指向句

## push/2026-12-02.2（2026-12-02 15:54）｜1 commits
- `13658a4` chore(manifest): 五份 ZCode 清单补 license / keywords / homepage（对齐 ZCode 插件规范建议字段；WorkBuddy 侧 16 项必填此前已全齐）
> 要点：五份 ZCode 清单补齐建议字段（license/keywords/homepage）

## push/2026-12-02.1（2026-12-02 13:42）｜2 commits
- `8565ed8` restore: 恢复 vendors/doubao-visualization（豆包宿主可视化技能按需分发包，README 仍在引用；误随结构提交的工作区删除被卷入，现还原）
- `bcab99c` reflow: 归鸿改纯技能（plugins/aquilair-reflow 纯 ZCode 插件 0.7.3，专家卡形态退役）；数据交付与路由两个纯 ZCode 插件退役（数据交付真本移入 fnb 包内并保留同步防漂移，路由技能随 hooks 退役）；aquilair-knowledge 六份快照全部退役（主本在 forge 仓，技能 zip 反向断言锁定不随包）；四专家包升号 1.3.2×3/1.1.2；巡检 C7 路由表检查随路由退役取消
> 要点：归鸿改纯技能；数据交付与路由插件退役（数据交付真本移入 fnb 包）；知识库六份快照全部退役（主本在 forge 仓）；恢复误删的 vendors 豆包可视化包；四专家包升号 1.3.2×3/1.1.2

## push/2026-12-01.3（2026-12-01 16:18）｜1 commits
- `2249bfe` refactor(structure): 业务仓结构重构——七个插件归入 plugins/ 各占一个自包含目录（五张专家卡 + 数据交付、路由两个纯 ZCode 插件），对齐 ZCode 插件仓库约定；人设 origin 与适配层合一；两级版本号（插件清单 + 技能 metadata.version）由口径闸门自动拦；三处清单一致校验；共享资产主本→副本同步脚本；打包改为拷目录的确定性打包；口径闸门检查函数截断漏洞修复（P0/P1/P2 此前从未生效）；启航配图口径收口为「数据类交付每次都配」；发版配置改目录发现 + legacy_before 旧标签迁移声明；专家头像统一为 512×512 方形版，清单介绍精简
> 要点：业务仓结构重构：七个插件归入 plugins/ 各占一个自包含目录；两级版本号闸门；口径闸门截断漏洞修复；启航配图口径收口

## push/2026-12-01.2（2026-12-01 09:44）｜1 commits
- `0fbd9d9` chore(release): 发版 v0.7.3——版本节+发版 tag
> 要点：v0.7.3 版本节入库（发版只推标签，版本节随后入库）

## v0.7.3（2026-12-01）｜发版 tag `v0.7.3`
新增回流专家卡「归鸿」（reflow-courier v1.0.0）：同事在 WorkBuddy 里对它说一句话，即可把本机 Aquilair 专家的技能改动打包成回流 zip（默认落桌面），升级专家前先收集；同事技能改动回传由手工跑脚本升级为一句话触发

## push/2026-12-01.1（2026-12-01 09:41）｜1 commits
- `63a6076` feat(reflow): 回流专家卡「归鸿」reflow-courier v1.0.0 接入——技能 aquilair-reflow（同事端收集脚本唯一事实源，--out 默认桌面）＋origin 人设行为约束＋骨架包＋evals 双件；插件 0.7.2→0.7.3；发版配置 order 追加 reflow-courier、人设模板改「独立专家：」
> 要点：回流专家卡「归鸿」reflow-courier v1.0.0 接入（第六卡：技能 aquilair-reflow 一句话打包同事技能改动，zip 落桌面）＋插件 0.7.3

## push/2026-11-30.3（2026-11-30 14:39）｜1 commits
- `6cb322a` feat(release): 业务仓切换目录发现模式——packages→packages_source（workbuddy/experts-src 自动发现，新包零配置接入）+ attachment_group_heading + profile_template 人设自动渲染 + 行标识去计数（业务应用 · 独立专家包）
> 要点：切换目录发现模式，新包接入零手工

## push/2026-11-30.2（2026-11-30 12:52）｜1 commits
- `8b24904` feat(release): 业务仓启用发版同步飞书——release-publish.json 升完整形态（多包：四张独立专家卡，①业务应用线），新增 tools/pack_workbuddy.py 四包装配打包（骨架+清单声明技能+.mcp.json+知识快照，从标签快照运行）
> 要点：业务仓接入发版同步飞书（多包）

## push/2026-11-30.1（2026-11-30 10:06）｜1 commits
- `515008e` chore(release): 启用远程一致性配置——origin+github 双远程自动同步与校验（push_record/release_record 自动镜像 + 发版预检）
> 要点：启用双远程一致性配置

## push/2026-11-26.3（2026-11-26 11:27）｜2 commits
- `a6dfb6f` chore(release): 升版 v0.7.2——清单版本推进 + CHANGELOG 版本节（actions 退役随版发布）
- `53ed4db` feat(retire): launch-assurance-actions 整体退役——主技能 v0.6.0+ 已读写一体（写确认五步+actions_run），该技能成空壳重复；引用面 10 处全清（路由表/薄壳/WorkBuddy 包/两 README/cases.yaml 4 断言口径跟随），lax 用例随技能退役
> 要点：发版 v0.7.2：launch-assurance-actions 退役（主技能读写一体收敛，引用面 10 处全清+lax 用例随撤）

## push/2026-11-26.2（2026-11-26 10:31）｜1 commits
- `e73bdf3` fix(launch): 数据环境表述改发版区单连接器 aquilair-mcp-servers——去掉环境随仓的 dev 分句（用户裁决），lint C9 清零；升版 v0.7.1
> 要点：发版 v0.7.1：launch 连接器表述修复（dev 分句退役、C9 清零，用户裁决用 aquilair-mcp-servers）

## push/2026-11-26.1（2026-11-26 10:07）｜4 commits
- `5c30adf` chore(evals): launch 新范式专项用例 lda-036~039 入库——2026-11-20 增补并实跑 pass³ 转正（12/12 全过，记录见 runs/），当时未随 push/2026-11-20.2 提交，本次补齐
- `553cbbc` fix(router): 路由表极米行同步更名 jimi-sdb 与五阶段/六方向新形态措辞（lint C7 修复）
- `821ba99` chore(release): 升版 v0.7.0——插件/市场清单版本推进 + CHANGELOG 版本节（极米 v2.5.2 回流随版发布）
- `b13f58f` feat(jimi-sdb): 极米技能 v2.5.2 新范式回流并更名 xgimi-sdb→jimi-sdb——MCP actions_run+轮询取代 fire 直调与本地脚本、五阶段动作链、六方向沙箱推演、refs 两件套、evals 12 条实测转制；agent 薄壳与 WorkBuddy 专家包 v1.1.0 同步对齐
> 要点：发版 v0.7.0：极米技能 v2.5.2 新范式回流并更名 jimi-sdb（fire 直调与本地脚本退役、五阶段动作链、六方向沙箱推演）；agent 薄壳与 WorkBuddy 专家包 v1.1.0 对齐；路由表 C7 修复；launch lda-036~039 用例补入库

## v0.7.2（2026-11-26）｜tag 待打 → launch-assurance-actions 退役（读写一体收敛）

- **launch-assurance-actions 整体退役**（2026-11-26 用户裁决「鸡肋」）：主技能 `launch-dynamic-assurance` v0.6.0+ 规则驱动改版时已读写一体（reasoning_modes 含 plan-then-execute、写操作确认五步、actions_run 工具链齐全），该技能（50 行 v0.2.2 旧血统、无独有知识）成空壳重复；hub-dev 源头仓早已单技能收敛，本仓属滞后清理
- **引用面全清（10 处）**：技能目录与 `evals/launch-assurance-actions/`（lax-001~003 随技能退役）删除；路由表行删＋分离规则改读写一体表述；agent 薄壳与 WorkBuddy 专家包挂载表（3→2 技能）、写必停卡改指本技能写确认五步；两处 README；`evals/launch-dynamic-assurance/cases.yaml` 4 处断言口径跟随（「转动作技能」→「按本技能写操作确认五步停等」）
- 素材在 git 历史可回看（`git show v0.7.1 -- plugins/business-hub/skills/launch-assurance-actions`）

## v0.7.1（2026-11-26）｜tag 待打 → launch 连接器表述修复（lint C9 清零）

- **launch-dynamic-assurance 数据环境表述改发版区单连接器**：`aquilair-mcp-servers`（aquilair-poc 端点），去掉「环境随仓」的测试区 `aquilair-mcp-servers-dev` 分句（2026-11-26 用户裁决「用 aquilair-mcp-servers」）——dev 双环境表述保留在 hub-dev 源头仓（测试区线正确），发版区技能绑定发版连接器；修复后 lint ERROR 清零（7 技能 PASS 2 / ERROR 0 / WARN 13 存量不阻断）

## v0.7.0（2026-11-26）｜tag 待打 → 极米技能 v2.5.2 新范式回流 + 更名 jimi-sdb

- **jimi-sdb（原 xgimi-sdb）整体回流**（测试区 aquilair-skill-hub-dev 用户实改版 v2.5.2 → 本仓）：自然语言模式·MCP 编排版——动作执行统一 MCP `actions_run`＋任务轮询（带唯一 `trigger_key` 幂等），fire HTTP 直调与本地计算脚本（fire_action/run_plan/chain_dump/four_world_local/recheck）整体退役；九环节收敛为五阶段动作链（点检 f1→毛需求 f2→供应分配 f3→替代与价目 f4→决策推演 f5），2×2 四世界推演改为 D1~D6 六方向沙箱推演；refs 收敛两件套 calibers/facts（旧 caliber/chain-playbook/platform/scenario-demo/dashboard-template 与 knowledge/ 知识卡退役）；workspace 迁至极米POC-NEW-Copy；evals 双件同步 12 条（WorkBuddy 17 轮实测对话转制，2026-11-20 实测基线）
- **agent 薄壳 xgimi-supply-demand-balancer 对齐 v2.5.2**：身份改 MCP 客户端与编排者（无本地回退引擎）、挂载技能更名 jimi-sdb、行为约束对齐「写后回查=幂等重提纪律／参数不跨卡」等新铁律、交付口径改技能自有输出规范（数据类图＋表并存、宿主 widget 内联出图）
- **WorkBuddy 专家包 xgimi-supply-demand-balancer v1.1.0**：镜像人设随 origin 同步、plugin.json 技能路径更名 jimi-sdb 与六方向措辞更新（README 补升版记录）
- **已知滞后**：`evals/jimi-sdb/cases.yaml` 仍为 v2.5.0 前血统（目录已随技能更名），待评估资产专项同步至 v2.5.2 血统（参照 launch 域先例不阻塞发版）
- **工厂同步**：skill-forge v0.3.2 skeleton 骨架基线以 jimi-sdb v2.5.2 重写（本仓不涉及）

## push/2026-11-20.2（2026-11-20 11:40）｜1 commits
- `08e6200` fix(manifest): .claude-plugin/marketplace.json 版本 0.5.2→0.6.0 对齐 .zcode-plugin/plugin.json——装配校验(install_aquilair_team --check)曾报 P3 版本不同步并连带 principles 巡检失败，对齐后全绿
> 要点：marketplace 清单版本对齐 0.6.0（修装配校验 P3 报错）；install_aquilair_team --check 全绿

## push/2026-11-20.1（2026-11-20 10:42）｜1 commits
- `37ade1b` chore: launch SKILL.md 同步连接器双环境表述（hub-dev 源头版）
> 要点：MCP 双环境表述同步；发版区连接器保持 aquilair-mcp-servers(poc)

## v0.6.0（2026-11-19）｜tag 待打 → launch 技能新范式回流 + 自含交付资产（解耦第一步）

- **launch-dynamic-assurance 整体回流**（测试区 aquilair-skill-hub-dev v0.3.1 → 本仓）：规则驱动推理改版——推理依据上收元数据四类定义（关系定路径/规则定判定面/动作定验证出口）、判定面快照与 patterns 打法退役（refs 收敛两件套 calibers/facts）、未知出口入收口步、分页取齐与缓存指令化；双子代理干净上下文行为评估通过（ab91760/c7e6b6b/c923872 演进线）
- **交付资产自含**（解耦第一步，工厂模板 fork）：references/delivery.md + scripts/ 渲染五件 fork 进技能目录，SKILL.md 指针改自有——不再引用共享 aquilair-data-delivery；第一版同源（工厂模板 v0.4.3 口径基线），此后自治演化
- 旧四层 references 退役（business-semantics/launch-assurance/mrp-playbook/storyline-playbook——知识已收敛进 calibers/facts）；evals 双件同步 47 条（35→47）
- **已知滞后**：evals/launch-dynamic-assurance/cases.yaml 仍为 0.4.0 血统 35 条（source 行号锚定旧节名），待评估资产专项同步
- 工厂模板三件套（skeleton/delivery-assets/knowledge-criteria）落 skill-forge 仓（本仓不涉及）

## v0.5.2（2026-11-13）｜tag `v0.5.2` → 出图策略对比结束，切回 V8 基线

- **出图策略切回 V8**（用户裁决）：data-delivery + 三 agent 配图行 + launch SKILL 交付段整文件恢复 v0.4.8 内容，router 三处配图行恢复（保留 xgimi 行），principles delivery-shape 锚点恢复「形态服从问题/图比文字更清楚」——对比期（v0.5.1）结束，回切口径措辞留在禁词库防回潮
- 对比材料：v0.5.1（子图伸缩基线）与 v0.4.8（V8 基线）各有完整 tag；Downloads 备份文件保留

## v0.5.1（2026-11-12）｜tag `v0.5.1` → 出图策略对比期回切

- **出图策略回退一个版本供对比**（用户指令）：data-delivery 横切规范 + 三 agent 配图口径行 + skill-router 三处 + launch SKILL 交付段 + principles.yaml delivery-shape 锚点，整体自 V8 基线（形态服从问题/图比文字更清楚才配图）回切至 v0.4.6 基线（**交付随子图伸缩：单对象/单边查看纯文本合法，跨对象子图分析类必配图表看板**，两档形态与脚本渲染通道不变）
- **V8 基线备份**：文件 `~/Downloads/data-delivery_SKILL_V8基线_v0.4.8_备份.md` + tag `v0.4.8`（不可变锚点）；对比期 V8 措辞不入 principles 禁词（保护切换自由）
- 对比方法：`git diff v0.4.8 v0.5.1 -- plugins/business-hub/skills/aquilair-data-delivery/` 看规范差异；宿主实测装 0.5.1 体验子图伸缩基线，切回 V8 = revert 本节回切 + bump
- xgimi 域配图口径豁免不受影响（不在 delivery-shape 影响面，挂账待统一）

## v0.5.0（2026-11-12）｜极米供需平衡域并入（新业务域）

- **新技能 `xgimi-sdb`**：极米（XGIMI）BOM 升级供需平衡操作台（受控执行型）——点检→影响→展开→分配→替代→风险→策略→方案→采购计划全链测算＋2×2 多沙箱推演对比；含 knowledge（FACT-CARDS/STATUS/sources）、references 六件、scripts 五件（fire_action/run_plan 等）。**以 xgimi-sdb 0.3.9 全量 zip 包为基底并入**（用户裁决 2026-11-12：以 zip 为准，0.3.10~0.3.12 瘦身线不采，独立插件 `xgimi-supply-demand-balance` 形态终结、本机缓存删除）
- **第四域专家（同日）**：origin 人设 `agents/xgimi-supply-demand-balancer.md`（极米供需平衡师，受控执行型样板重铸）＋ WorkBuddy 独立专家包 `workbuddy/experts-src/xgimi-supply-demand-balancer/` v1.0.0（龚衡平，四件套齐，头像暂占位复用 mfg 待设计替换）；装配脚本 `install_aquilair_team.py` 加第四包＋xgimi 口径闸门豁免（PRINCIPLES_GATED_PKGS 分离，与 hub 仓 surfaces 不登记对称）；本机真装配全绿（四包校验通过、AGENT_SYNC 逐字一致、旧团队包 marketplace 残留登记顺手摘净）；hub README/agents README/workbuddy README 同步四域四专家
- **接线适配仅 4 处**（其余内容零改动）：SKILL.md 两处 MCP 服务名 `aquilair-mcp` → `aquilair-mcp-servers`（旧名 2026-11-05 停用）；knowledge 位置说明「插件根目录」→「技能目录内」；FC-25 备用通道卡改记并入后新事实（与各域共用同一网关连接，独立备用通道不复存在）
- **evals 资产抢救入库**：`evals/xgimi-sdb/cases.yaml`（16 条草稿 mature: false，锚定 0.3.9 形态）＋ 11 份实测 runs（2026-10-26~11-02，自旧独立插件 0.3.12 缓存迁出）＋ demo-case/demo-script 两知识源（xgimi-006 勘误对照用例的判定背景）；技能内 evals 双件（evals.json 16 条 + trigger-queries.json 正 6 负 5）按 agentskills.io 出厂标准补齐；evals/README 目录树与套件状态同步
- **接线五处**：README 技能表＋workspace 表加行；skill-router 路由表加行（特征词「极米/XGIMI/X20/X30 BOM 升级」与 launch 域「供需分配」区分）；plugin.json＋marketplace.json description 加域、version bump 0.5.0（两处同步）
- **已知口径差异挂账**：xgimi 0.3.9 交付口径为「凡呈现查询数据必可视化」（域内 delivery.md 五段式），与 V8 横切基线「图比文字更清楚才配图」不同——路由表已声明 xgimi 行「不恒叠加 aquilair-data-delivery」如实隔离，统一裁决留待后续
- 后续项：技能内 evals 双件（evals.json + trigger-queries.json）待补齐；16 条用例本仓 pass^3 回归转正前不视为 mature

## v0.4.8（2026-11-10）｜tag `v0.4.8` → facts 实测补录收口

- **facts.md 补三条 2026-11-10 WorkBuddy 实测发现**（99aa5b3）：Warehouse 无 wh_type（42201）、max_purchase_date 第 4 周非法日期（RULE_F8D3E28432C04B4B 计算异常）、relation_counts 首调偶发超时重试即通
- 流程备注：该补充在 v0.4.7 打 tag 后追加，触发 P3 闸门拦截（内容变更未 bump）——按「只进不退」规则 bump 0.4.8 收口而非重打 tag；v0.4.7 的 facts.md 不含上述三条

## v0.4.7（2026-11-10）｜tag `v0.4.7` → feat/v8-merge（MR：launch 域 V8 大吸收）

- **launch 域大吸收**：同事包 `aquilair-launch-poc-v2`（V8 rev248 文档基线的 fork 重写版）融合进仓，经用户四项裁决：① 网页兜底（MCP 不可用读已登录网页）**不吸收**——保持「不可达如实报告」纪律，该条款删除；② data-delivery 横切层换其基线（不强制配图 / 图比文字更清楚才配图 / 强制结论可信·口径清楚·数值一致·来源可追）并融合我方子图判据（跨对象/多实体联动分析图更清楚）；③ launch-assurance-actions 吸收后 WorkBuddy 启航专家挂载（WorkBuddy 侧另行处理）；④ 一步到位一个 MR
- **读写分离**：`launch-dynamic-assurance` 0.4.0（问答，以同事 0.3.0 为基线重写）+ `launch-assurance-actions` 0.2.2（新技能，动作受控执行：创建/修改计划、生成预测与物料需求、重算齐套、确认下发采购计划、模拟下发、新建模拟根计划；确认卡融合为「环境/实例/动作链/参数/影响/不可逆性 + 执行前快照」）
- **references 改名重写**：storyline-playbook / business-semantics / mrp-playbook / launch-assurance 四件以同事版为基线替换并回灌我方实测（supply_type 写值映射 purchaseorder/batchinventory 与 ALLOCATED 进 business-semantics「决策枚举」表与 mrp「有效供应与状态处理」节）；facts.md 我方版为基线增量吸收（类型坑表行 / 事项与齐套两清单口径）；旧三件（domain-model / material-purchase / readiness-playbook）移 `retired-skills/launch-dynamic-assurance-refs/` 备查
- **治理资产保留**（语义在场）：子图锚定探查循环（深度=元数据关系与基数驱动，禁动词枚举）融入其「回答流程」；principles 四条口径锚点更新（delivery-shape 换「图比文字更清楚 / 形态服从问题」新短语，stale_variants 保留全部历史禁词并追加本次变体，surfaces 加 launch SKILL 与 actions SKILL）；facts.md 实测资产零丢失（写值映射 / relation_counts 语法 / System 检查日 / entity_ 通道不稳 / DSL 方言）；save_meta.py 缓存机制保留；lda-014~017 伸缩行为断言不弱化
- **人设与路由**：launch-poc-advisor 吸收「取证者与解释者」定位与核心能力五条（首轮采购方案三态表述），挂载技能表 +launch-assurance-actions，新增触发词（上市事项进度/采购计划三态/模拟根计划）；fnb/mfg 配图条款对齐新横切基线；skill-router 路由表加 actions 行 + 复合裁决补「问答与动作分离」
- **evals**：`evals/launch-dynamic-assurance/cases.yaml` 扩至 35 条（lda-001~013 按 V8 基线口径跟随并逐条注明；lda-014~017 断言不动；lda-018~035 为同事 21 条用例中问答类 18 条转入，mature: false 草稿待复核）；新建 `evals/launch-assurance-actions/cases.yaml`（lax-001~003 动作类，草稿）；技能内 evals 三件同步（actions 补齐 evals.json + trigger-queries.json 出厂双件）
- WorkBuddy 侧（workbuddy/ 目录）本版本不动——三人设镜像与新技能挂载由总监工后续工作令处理

## v0.4.6（2026-11-10）｜tag `v0.4.6` → cdb6112

- 供应链中枢顾问拆分为 `fnb-inventory-analyst`（餐饮库存诊断师）+ `mfg-transfer-planner`（多工厂调拨专员）两独立域 agent，与 `launch-poc-advisor` 三足鼎立（MR !3；配图口径经总监工验收返工对齐子图伸缩——767e6ba）
- 行为口径治理基建入库：`principles.yaml` 单一事实源 + `check_principles.py` 双端闸门 + lint/install 挂接（MR !4）
- **历史瑕疵，如实记录**：MR !4 携带的 data-delivery 冲突条款括号修复（e0fa0b5，经 cdb6112 合入）在本版本号下入库——0.4.6 于 0302c05 bump 后 plugins/ 内容仍有变更未再 bump，出现同版本号双快照窗口。**自 v0.4.6 起规则：内容变更必 bump（两处清单同步）**，由 P3 闸门自动拦截
- tag 锚点说明：按「同版本相关 commit 取后者」锚定 cdb6112（0.4.6 版本号下内容终态入库点），而非 bump commit 0302c05——保证 tag 内容与该版本号最终分发形态一致

## v0.4.5（2026-11-10）｜tag `v0.4.5` → ec4afbb

- skill-router 横切配图口径对齐子图伸缩：路由表 / 复合裁决 / 反合理化表三处补「分析类配图、单对象单边查看纯文本合法」，消除横切层旧「必须配图」残留（WorkBuddy team-lead 6 分钟事故溯源发现的漏网点）
- 两处清单同步 bump 0.4.5

## v0.4.4（2026-11-10）｜tag `v0.4.4` → 7959bc3（MR !2 相关）

- launch 域交付深度改本体子图锚定驱动伸缩：单对象/单边查看纯文本交付合法，跨对象子图诊断保持强制看板（两档不变）；探查循环增子图锚定规划步（元数据关系与基数驱动）
- lda-014~017 用例授权转正（17/17 mature）+ 三项口径实测同步（objects_relation_counts 打通复验 / workspace 实测 published v1.100.0 / supply_type、allocation_status 数据侧写实测值）
- MR !2 内容先合入 main（bdb0c9a），发版两处清单同步 bump 于 7959bc3

## v0.4.3（2026-11-09）｜tag `v0.4.3` → 1d44ff8

- data-delivery 出图通道改脚本渲染优先：模型只写规格 JSON，`render_dashboard.py` 确定性渲染（12 图型，实测毫秒级）；负值与未注册图型 fail-fast 拦截；新增成员回传与主理人不重复出图条款
- fnb/mfg/launch 探查循环补互不依赖查询同消息并发纪律；launch 出图口径同步 + fnb 补 Playbook 叠加引用
- ddl-009 口径修订 + ddl-010 新增并转正，夹具回放回归 19/19 全绿（渲染脚本 v1.1.1）
- 市场清单版本号补同步（1d44ff8）：上笔发版只 bump 插件清单漏了市场层，致 ZCode directory 市场侧仍显示 0.4.2 无更新入口——**tag 锚定两处清单齐备点 1d44ff8**（d1de058 bump 插件清单 + 1d44ff8 补市场清单，取后者）

## v0.4.2（2026-11-05）｜tag `v0.4.2` → c5730b6

- 旧上市保障技能 `launch-readiness-diagnosis` 与配套顾问 `new-arrival-advisor` 移出插件分发（`retired-skills/` 备查），联动路由表 / 评估配置 / 知识标注

## v0.4.1（2026-11-05）｜tag `v0.4.1` → f9c5ffb

- MCP 网关双名收敛为单名 `aquilair-mcp-servers`：`.mcp.json` 单条目、技能 / 文档 / 脚本 / 评估统一改名、lint 兼容旧名过渡

## v0.4.0（2026-11-03）｜tag `v0.4.0` → 03f5e85

- 收录 `launch-dynamic-assurance`（新品上市POC动态保障）：技能 + agent + MCP 条目 + 路由表；旧 `launch-readiness-diagnosis` 标记退役过渡
- 本版本号下陆续同步 launch 技能 poc 0.1.2~0.1.13 演进（storyline 瘦身、agentskills.io 规范对齐、fetch_meta 预取、实测判据同步等 20 余笔，含 P6 总验收修复 b0783aa）

## v0.3.3（2026-10-30）｜tag `v0.3.3` → b42b35f

- 实时为准探查循环改版 + data-delivery 减法改版，双轮回归全绿（72/72 + 18/18）

## v0.3.2（2026-10-29）｜tag `v0.3.2` → ee101ec

- `launch-readiness-diagnosis` 技能随包分发：简单档静态看板落档修订 + facts 平台行为更新（裸 base 查询 422、select 字段名严格校验）

## v0.3.1（2026-10-28）｜tag `v0.3.1` → 7f93365

- data-delivery 出图通道路由化：铁律不变、渲染外置，豆包 / ZCode / WorkBuddy 三宿主各装可视化工具，`viz-templates` 降兜底；`doubao-visualization` 技能包入 `vendors/` 按需分发
- evals 断言扩宿主方言 + 新增 ddl-009
- 版本号下后续入库：launch-readiness-diagnosis 五处接线接入（9387993）等，随 v0.3.2 分发

## v0.3.0（2026-10-26）｜tag `v0.3.0` → 5abe6f4

- 拆分为智能应用中枢（hub 0.3.0）与业务锻造师（forge 0.1.0）双插件：单仓双插件目录迁移，三宿主清单与 marketplace / WorkBuddy 分家，路由表与零件图跨插件引用同步，业务技能文件零内容改动
- 前身：本仓由原单插件仓经 filter-repo 双仓拆分而来（1bd4ffa，市场清单初建 0.3.0）

---

更早历史（v0.2.x 及以前，双仓拆分前）见 `git log` 原始提交记录，不在此展开。
