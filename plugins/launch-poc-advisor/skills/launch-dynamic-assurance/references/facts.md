# 接口行为手册（launch-dynamic-assurance）

> 定位：只记**工具与服务端行为坑**。`objects_query` 等数据工具自描述为空，方言表由本手册自备（2026-11-13 复测：list_rules/workspace_model 等元数据工具描述已由平台补齐，数据工具仍空）。
> **数据实态一律现查**：发布/重置**可能**清实例数据（行为不稳定：2026-11-13 发布 v1.160.0 后实例全清、基础历史保留；**2026-11-17 发布 v1.161.0 实测未清**——29 条预测需求/300 条门店档案均在）——发布后数据存活一律现查、不预设；任何「已灌入/已存在 N 条」的记载都是快照，不作依据；实体/属性/关系/规则清单以 `metadata_list_*` / `metadata_workspace_model` 实时返回为唯一权威。
> 配置：workspace_id=01a19ac6-4c5f-7000-8c2d-4cfe7158ca8f（新品上市POC-最新版）；MCP 服务=aquilair-mcp-servers。
> 铁律修改必须先有实测证据；条目挂工单，服务端修复后即删。业务口径见 calibers.md。

## 工作区接入

- workspace_id **逐字核对**；网关下存在相近名项目（「新品上市POC—V2.0」「新品上市保障（废弃）」等），同名不同物、数据互不相通，**禁止按名称模糊匹配**。
- 发布态以 `list_workspaces` 实时返回为准；发布后又修订会回退 draft（409 判据见动作执行节）。

## ObjectSet DSL 方言（2026-11-13 复测）

- 裸 base 查全量：`object_set={"type":"base","objectType":"<实体 code>"}`；条件查询必须 filter+where（缺 where 报 42200）：`object_set={"type":"filter","objectSet":{…base…},"where":{…}}`。
- 算子放 `type` 键（非 operator 键，传 operator 报 42200）：`{"type":"eq|neq|lt|lte|gt|gte|in|containsAnyTerm","property":"<属性 code>","value":<标量或数组>}`；组合 `{"type":"and|or","children":[…]}`；取反 `{"type":"not","child":{…}}` 用单数 child（传 children 报 42201，本项目特有）。
- `property` / `select` 只认属性 code（传 PROP_ refCode 报 42201）；臆造字段名报 42201——用 `metadata_object_neighborhood` 核对实名，不靠猜。
- `objectType` 传实体 code（正式实体传 OBJ_ refCode 亦被接受）；遇 40401 以元数据对象清单核对实名（历史 entity_ 实体已全部正式命名，见缺陷表结案条目）。
- 分页只认 `page_token`（`page` 被 pydantic 拒绝）；`totalCount` 需显式 `include_total_count=true` 且返回是**字符串**，比较先转型。
- **排序仍不可用**（2026-11-13 复测：对象值式与 property-direction 两形态均 42200，其余形态此前亦全拒；工单 TK-排序）——排序在客户端做。
- 大表必须过滤+分页；过滤后抽查返回与条件一致。

## 工具行为

- **权限层故障形态（2026-11-17 主会话+子代理双通道实测）**：元数据端点（list_workspaces/neighborhood/workspace_model）全 HTTP 403 business code 30001「缺少权限: metadata:project:view」+ 数据端 `objects_query` 报「权限服务不可用，请稍后重试」——**非瞬时故障**（15s/60s 间隔重试均失败），属凭证权限丢失/过期或平台权限服务故障，与查询姿势无关；处置=不盲目重试刷屏，请用户宿主重连/重新授权或平台方核查；期间读取异常一律→待核查，不判业务未完成，无数据不出图不以演示值顶替。
- `objects_get`：object_type 传实体 code + 主键值；实例不存在报 40402——判断「类型是否可查」必须用 `objects_query`（40401 才是类型问题）。
- `objects_links`：关系 code 均为 rel_ 生成名，关系实名用 `metadata_workspace_model` 的 relations；link_codes 省略展开全部出边。
- `objects_relation_counts`：三必填参数形态——`source_object_type` + `source_object_set` + `relations:[{"relationCode":"rel_<生成名>"}]`（对象数组；描述所写 REF_ 形态不认报 42200；关系不匹配报 42201）；`relatedCount` 是**字符串**；**首调偶发 ReadTimeout 重试一次即通，不把瞬时超时报成不可用**（工单 TK-relcnt 至描述修正）。
- `metadata_workspace_model`：全量模型载荷大（2026-11-03 观测约 560KB），警惕截断——截断时退回 list_object_types（轻量）+ neighborhood（depth 上限 10）。
- `metadata_list_actions`：已含 apiName（2026-11-12 实测；历史版本不含）——权威源仍是 `workspace_model.actions[].apiName`；**动作数量随平台迭代递变（11-03 计 15、11-13 计 19、11-17 计 18——首次观测回落），清单与计数以实时返回为准**。
- `metadata_list_algorithms`：外部优化 webhook 摘要，本项目清单空（存档脚本按空清单写占位）——承载结论见 calibers.md·能力边界。
- `actions_task_status`：task_id 必须 UUID（非 UUID 报 400 即为连通证据）。
- **系统日期实体（演示检查日）**：objectType 传 `LaunchSystem`（2026-11-12 实测：旧名 `System` 已漂移报 40401，实名现查对象清单），主键 `launch_plan_id`，字段 `system_date` / `system_time`——演示检查日随环境重置变化（两次观测 2026-10-28 / 2026-10-18），**每次现查，不引用历史观测值**。
- **关联冗余字段（跨对象取数入口）**：dish_id（饮品）/ wh_code（仓库）/ demand_nr（需求单号）等关联主键以冗余属性落在实例上——关系遍历不稳或 relation_counts 报错时，直接以冗余字段做 query 过滤；字段全集以实时元数据为准。
- **枚举实测变体（数据侧写值 ≠ 文档口径值，2026-11-09 实测）**：`supply_type` 数据侧写小写连写 apiCode（purchaseorder/batchinventory，↔业务口径大写值），**按文档大写值 filter 会查空**；`allocation_status` 实测另见 ALLOCATED。处置：条件查空且用文档口径值时，优先怀疑写值风格差异、改传实测 apiCode 复查；语义解释沿用业务口径（枚举口径表见 calibers.md），如实报告差异不臆造映射。（2026-11-13 数据重置后暂无法复验，坑保留。）
- **字段类型陷阱（文档类型 ≠ 实际类型）**：文本型数值（final_target_sales_qty——参与计算前校验格式，空值不转 0）｜整型标记（confirm_flag/send_flag）｜布尔标记（cancel_flag/close_flag）｜浮点型日期（max_purchase_date 类、latest_delivery_date——不能未经核实当日期解析，解析不了报待核查）。类型以实时元数据为准。
- **物料需求单位口径（易错，差 5000 倍实测）**：`material_demand_qty` 单位是物料 `base_uom`（如「筐」）**不是** `bom_uom`（如「g」）；换算乘 `bom_uom_factor`；展示必须标对单位；缺换算定义时禁止跨采购/基础单位相减。

## 动作执行

- `actions_run` 实际为**异步**：返回 `{taskId, executionMode:"ASYNC"}`（工具描述所写同步与实际不符）；快任务结果一并带回，慢任务经 `actions_task_status` 轮询至 `completed_at`；`trigger_key` 幂等（重试同 key 返回原任务 duplicate=true）。
- **branch 口径**：`actions_run` 的 branch 接受 id 或 name；`objects_query/get` 的 branch **只认 name**（传 id 报 40403）——统一用 name。`objects_list_branches` 当前仅 main；沙箱推演先 `objects_create_branch`（写操作走确认卡），清理用 `objects_delete_branch`（参数是 name）。

| 失败形态 | 判据 | 处置 |
| --- | --- | --- |
| 409 business code 20301「本体项目尚未发布」 | `list_workspaces` status=draft（或 publishedAt<updatedAt） | 与 apiName/branch/参数无关（实测假动作名同错）；请平台方重新发布，**不重试刷屏** |
| 400 business code 10000「须提供目标实例」 | data 类动作未传 `instances` | 传 `instances:[{"entity_ref_code":"OBJ_…","instance_ids":[…]}]`（此处 entity 用 refCode，与 objects_* 的 code 不同） |
| FAILED + `404 page not found` | 函数包未部署（executionTimeMs 个位数即返回） | 如实报该函数不可用，不重试、不说成成功 |
| FAILED + TypeError missing argument | **函数已真执行**（百毫秒级）但入参未送到 | **首查 `caller_params` 键名不带 `$` 前缀**（动作定义写 `$name`，传参用 `{"name":…}`；带 `$` 或嵌 params 层均复现）；排除后按假成功空参空跑处置 |
| SUCCEEDED 但数据未变 | 空参空跑（`parameters:[]`，配置缺陷工单 TK-inputmapping）或函数空实现/查询不匹配 | **SUCCEEDED≠生效**——同分支复查目标字段，无变化如实报「执行成功但未产生预期变更」，不重试刷屏 |

- **data 类动作全链路已实测可用**（2026-11-03，「创建新品上市计划」沙箱真实落库）：参数清单从动作定义取 → caller_params 按 `$name` 去前缀传值 → 更新/删除类补 `instances`。
- 建议先沙箱分支试跑，核对后考虑 main。

## 服务端状态（现查纪律）

- **规则清单变化快，标记现查**：规则名自带状态前缀（【待处理】/【待讨论】/【无计算规则方案】，v1.160.0 实测 55 条 → v1.161.0（2026-11-17）实测 53 条，逐版本递变实证），引用时逐条核对 `metadata_list_rules` 实时返回并原样带出标记——**历史「某规则待处理」的记载不作依据，前缀会变**。
- **日期算术类规则（预计到达日期/最晚发货日/预计延期天数）平台标注「日期算术方言支持待引擎验证（OQ-08）」**——相关日期字段引用时注明此限制。
- 能力承载（无哪些动作/算法/字段）以实时元数据清单为准，见 calibers.md·能力边界口径。

## 元数据缺陷（服务端待修；修复即删）

| 缺陷 | 现象与处置 | 工单 |
| --- | --- | --- |
| ~~4 实体无正式 code~~ **已修复（2026-11-13 结案）** | 历史销量/采购计划/采购方案/系统实体曾为 entity_ 名通道不稳；现均已正式命名可查。教训：通道类记载一律现查重验 | TK-code（结） |
| MaterialSupplier 主键口径 | 文档主键 strategy_code，实态 material_supplier_code——以实时元数据 isKey 为准 | TK-主键 |
| 供应按时判定字段缺失 | SupplyDemandAllocation 无 expected_* 两字段（文档有公式系统无）——改由 supply_available_date vs 需求日期现算「展示口径」 | TK-sda字段 |
| 库存指标字段缺失 | MaterialInWarehouse 缺 available_inventory_qty/dii 等指标字段——相关指标不承诺 | TK-miw字段 |
| 划线属性未同步清除 | DishLaunchPlan（4）/ReferenceDishBinding（9）/ForecastSalesDemand（3）/MaterialDemand（3）/SupplyDemandAllocation（1）文档划线但系统仍在——元数据为实、文档为背景，引用前双核对 | TK-划线 |
| 规则产出非法日期 | max_purchase_date 曾现 20261199 等非法值（规则计算异常，该字段页面类型为浮点）——原值呈现标「待核查」，不修正不据此排期 | TK-非法日期 |
| Warehouse 无 wh_type 属性 | 仓库维度过滤用 wh_code，不臆造属性 | — |
| 关系缺口 | Dish→历史销量、根计划自关联、物料在仓→采购/预测 3 条缺失——参考品历史经 ref_launch_plan_id 属性中转、在途经 supply_nr 中转；关系缺失如实报告不自行拼接 | TK-关系 |
| 数据工具 description 为空 | objects_query 等描述空串，方言表由本手册自备；元数据工具描述已补齐 | 低优先 |
