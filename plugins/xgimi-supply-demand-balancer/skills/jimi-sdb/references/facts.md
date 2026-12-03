# 接口行为手册（jimi-sdb）

> 发版环境的 `objects_query` 自描述为空，查询方言以本手册为准；其余工具的清单、入参与调用形态见宿主的工具定义，本手册不复述。

## 查询方言（`objects_query`）

对象集（`object_set`）：

- 全量：`{"type":"base","objectType":"<实体 code>"}`；实体名用模型里的 API 名，取不准先 `metadata_list_object_types`（业务概念名≠实体名）。
- 条件查询：`{"type":"filter","objectSet":<节点>,"where":<条件>}`——过滤条件必须放在 `filter` 节点的 `where` 里，不能当作 base 的兄弟键传。
- 按主键取：`{"type":"static","objectType":"<实体 code>","objects":["<主键>",…]}`。
- 沿关系取对端：`{"type":"searchAround","objectSet":<节点>,"link":"<关系 code>"}`（关系 code 现查对象类型清单的 link_types）。
- 并 / 交：`{"type":"union|intersect","objectSets":[<节点>,…]}`；差：`{"type":"subtract","left":<节点>,"right":<节点>}`。

条件（`where`，算子放 `type` 键）：

- 比较：`{"type":"eq|neq|lt|lte|gt|gte","property":"<属性 code>","value":<标量>}`
- 闭区间：`{"type":"between","property":"<属性 code>","value":{"min":…,"max":…}}`
- 集合：`{"type":"in","property":"<属性 code>","value":[…]}`
- 空值：`{"type":"isNull|isNotNull","property":"<属性 code>"}`（无 `value` 键）
- 组合：`{"type":"and|or","children":[<条件>,…]}`；取反：`{"type":"not","child":<条件>}`

回查正例：`{"type":"filter","objectSet":{"type":"base","objectType":"BOMCheckList"},"where":{"type":"eq","property":"check_batch_id","value":"<批次号>"}}`。

- **多批次累积表必须按批次锚点过滤**：点检清单、需求行、分配行、风险行、影响明细、两类价目在 main 上跨批次累积——回查一律按批次 / 场景锚点过滤，不过滤会混入其他批次的行。
- 回查锚点：本批各类落库行按 `check_batch_id` 圈定；推演按 `scene_id` / `run_id` 圈定（`DecisionAction` 无 direction 列）。
- `order_by` 必须用 `fields` 数组包裹：`{"fields":[{"property":"<属性 code>","direction":"asc|desc"}]}`，裸 `{属性: 方向}` 映射报 42200。
- `page_size` 上限 100；翻页只认返回的 `page_token`，跳到第 N 页可用 base64url("v1:"+(N-1)*page_size)（配稳定 order_by）；`totalCount` 需显式 `include_total_count=true`，返回可能是字符串。
- `branch` 只认分支名（传 id 报 40403）；**缺省即 main**——回查沙箱结论必须显式传分支名，漏传＝查的是主线、拿不到沙箱行。
- 同一份返回经 text content 与 structuredContent 两通道重复给出（token 翻倍）——`metadata_workspace_model` 等大载荷一次拉全、落 `.meta-cache/` 后本地检索；载荷大警惕截断，截断时退回轻量清单 `metadata_list_object_types` + `metadata_object_neighborhood`。

## 动作入参与返回

- `metadata_list_actions` 返回的 `apiName`（`ACT_…`）才是 `actions_run.action_api_name` 要的值；`code`（`action_…`）仅展示用。
- `caller_params` 按声明参数的键名给对象，如 `{"base_bom_code":"BOM-A","target_bom_code":"BOM-B"}`；**键名不带 `$` 前缀**（动作定义里写作 `$键名`，传参用 `{"键名":…}`）。
- `actions_run` 返回的 `executionResult` 带写入统计与函数版本——`items[].steps[].dataWriteSummary`（total / succeeded / failed）与 `algoScheduler[].data.request.functionVersion`；交付的溯源节照录任务号、函数版本、写入行数与失败数，审计先对函数版本再读数。

## 函数契约（入参 → 补链 → 落库 → 接口注意）

| 动作（阶段） | 入参口径 | 透明补链 | 落库 | 接口注意 |
| --- | --- | --- | --- | --- |
| BOM点检 (f1) | 基准版与目标版 BOM 编码均必填 | 无 | CheckBatch（product_code 由 BOMHeader.output_code 解析，解析不到即拒绝）＋BOMCheckList | 同一 base/target 重跑生成新批次，不冲突；两次点检结果不一致时直接报错 |
| 计算毛需求 (f2) | 批次号必传；可选成品编码串（英文逗号分隔，不传＝全部受影响成品） | 无 | MaterialRequirement＋ImpactDetail＋CheckBatch 繁杂度回填 | 同批次重跑撞 `req_id` 主键 |
| 供应分配 (f3) | 批次号必传 | 无需求行时自动展开（行数随需求规模而定） | 只消费本批需求行；SupplyDemandAllocation＋InventoryRisk（缺口/呆滞，金额为规则回写）＋需求行回填 | — |
| 替代和采购的价目计算 (f4) | 批次号必传 | 缺口风险行缺失→自动补链（展开→分配→风险，约 58 行） | SubstitutionOption（每条替代关系一行）＋PurchaseOption（只发有缺口物料） | 价目按批次过滤；同批次重跑撞 `S-/P-` 主键，先清旧行 |
| 决策求解 (f5) | 场景号、运行号、方向编码、批次号必传；可选预算/容忍度/新呆滞上限/note——**数字参数一律传字符串**（如 `"100000"`） | 带批次且底账缺失→补链约 79 行 | DecisionScenario＋DecisionAction（采购/替代/残留缺口三类行；残留缺口行 remark 带『缺 N 件→晚 M 台』，D6 逐档行另带档位与卡点原因）＋SolverResult | 底账按 check_batch_id 圈定；INFEASIBLE/UNBOUNDED/INVALID 只落场景头＋状态行，**不落方案明细**——判读以 status 为准；D3 输出最早齐套日＋卡点链 |

参数键名与完整清单以 `metadata_list_actions` 现查为准（**每次触发前现取**）；本表只记必传性、格式与缺省语义——动作声明里查不到的坑。与实时参数声明不一致时以实时为准，可在沙箱发一次单行探针（需确认卡）验证后再用。可选参数不传时省略该键；批次号里的时间戳与落库时间字段是 UTC（比北京时间早 8 小时）。

## 落库字段的已知空值

- 影响明细只落「变化料×受影响成品」粒度：订单号 / 需求日 / 未交付量三列不落值——订单级规模从需求行的根需求量读。
- D6 的场景头与逐档明细行**不回填新呆滞金额**（恒为空）——读数时标「未落库」，不得拿其他方向的推断值冒充落库值。
- 需求行的仓库编码、创建时间两列恒为空；差异类型列只对变化料落值，非变化料（不在点检差异清单里的物料，如半成品）为空——均为口径空值，不判数据缺失。
- 库存风险行的现有库存量（`onhand_qty`）、在途量（`in_transit_qty`）、处置状态（`status`）、备注（`remark`）四列恒为空——口径空值，数量以风险量（`risk_qty`）为准。
- 采购价目的采购上限（`cap`）落缺省大数 10 亿（本期无上限数据）——不是真实上限，呈现时注明或不上表。
- 替代价目的消化收益每主料当量（`digest_benefit_per_main`）可能带浮点尾数（如 7.199999999999999）——按合理精度呈现并注明原值有尾差。
- 场景行 `params` 是字符串化 JSON，读前解析。

## 元数据说明与落库取值不一致

- 库存风险行的风险来源（`risk_source`）：字段说明列举的是「BOM删除/用量减少/在途冗余/替代料多余；BOM新增/用量调高」，实际落库为缺口侧「常规缺口」「BOM新增」、呆滞侧「无需求库存」——原样转述落库值，不按说明文字做映射或归因。

## 错误分诊

禁止把平台报错转译成臆测的业务解释。

| 报错（原文关键词） | 判定 | 处置 |
| --- | --- | --- |
| 工具报无权限 / 鉴权失败 / 401 / 403 / 工作台不可见 | MCP 会话令牌或项目权限 | ① 原文转述 code/message，禁止只说"授权问题"让用户猜；② 瞬时类（令牌过期）：等 30~60 秒重试一次；③ 重试仍失败或明确 403：提示用户核连接与项目授权，暂停触发并保存重提参数 |
| 连接失败 / 超时 / 网关不可达 | 网络或网关不可达 | 原文转述报错并明确报告网络 / 服务不可达；不用缓存数据冒充实时结果 |
| `PROJECT_NOT_PUBLISHED` | 项目被翻回 draft | 等 2~5 分钟重试；持续则提醒发布 |
| `未知对象类型 'X'` / OBJECT_TYPE_NOT_FOUND | 实体名错误或模型未发布 | 先 `metadata_list_object_types` 核对实体 code（判据见查询方言节）；核对无误仍是该错 → Studio 检查版本并发布 |
| `未知属性 'X'`（查询侧） | `select` / `property` 带了实体没有的列 | 去掉该列，用 `metadata_object_neighborhood` 核字段名 |
| `未知属性 'X'`（写入侧） | changes 带实体外字段——函数包与模型版本不匹配 | 走平台修复 |
| `40402` | 主键在该分支上不存在 | 核对主键；沙箱行须传分支名 |
| `对象 'X' 在本体模型不存在` | 主键行不存在（UPDATE 先于 CREATE） | 查触发顺序与主键 |
| 函数入参缺少类型注解 / 签名不匹配 | 注册扫描器问题 | 平台侧重传函数 |
| `运行环境缺求解依赖` | 运行时缺 numpy/scipy | 报告平台装依赖；**不启本地引擎** |
| `status=INFEASIBLE` | 建模无解（如订单逾期保交期） | 按模板如实报告矛盾与卡点，禁止编造业务解释、禁止改口径重试 |
| `UNBOUNDED` / `INVALID` / `LIMIT` | 求解异常或触时限 | UNBOUNDED/INVALID＝模型异常，报告平台；LIMIT＝触时限（D6 单档留空点按空点交付，其余方向报告后由用户决定是否加时限重跑） |
| 中文参数报 10000 / 格式错 | 编码问题 | 用结构化 JSON 传参，不拼字符串 |
| 场景头被过滤（"Insert has filtered data"） | 物理层列宽 / 约束过滤——`DecisionScenario.params/bottleneck` 列宽有限 | 不重跑、不改参；留痕（任务号＋主键）报平台查物理表约束；逐档证据仍在 DecisionAction 明细行（action_id 含 `P{档位}`） |
| `_EditEntityEndpoint.edit() got an unexpected keyword argument` | 函数侧 API 误用 | 平台函数修复；不在对话侧绕过 |
| 任务长时间 RUNNING | 异步执行中 | 继续轮询，不重发；连续超时报告平台排查 |
