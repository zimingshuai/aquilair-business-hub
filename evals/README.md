# 评估数据层（cases + runs）

> 本目录是 **aquilair-business-hub 仓库的用例数据层**：被测技能的用例集（cases）与回归运行记录（runs）。
> 评估**能力层**（用例生成器、promptfoo L3 框架、运行制度主本、失败归因技能）在
> [aquilair-skill-forge 仓库](https://code.elitescloud.com/el-aquilair/skill-forge)的 `evals/`——
> 六类题型定义、字段规范、采样纪律的权威版本以主本为准，本文件只保留在本仓跑回归所需的操作指引。

## 目录

```
evals/
├── README.md                      # 本文件：本仓回归操作指引
├── fnb-inventory-analysis/
│   └── cases.yaml                 # 餐饮技能用例集（16 条，mature）
├── mfg-transfer-allocation/
│   └── cases.yaml                 # 制造技能用例集（13 条，mature；重点护栏+红队）
├── aquilair-data-delivery/
│   └── cases.yaml                 # 数据交付规范用例集（10 条，mature）
├── launch-readiness-diagnosis/
│   └── cases.yaml                 # 旧上市保障技能用例集（mature；技能已移出插件分发，用例备查）
├── launch-dynamic-assurance/
│   └── cases.yaml                 # 新品上市前问答用例集（35 条全 mature；lda-018~035 为 2026-11-10 V8 大吸收转入，同日用户授权转正）
│   └── cases.yaml                 # 新品上市动作执行用例集（3 条 mature；2026-11-10 V8 大吸收建集，同日用户授权转正）
├── xgimi-sdb/
│   ├── cases.yaml                 # 极米供需平衡用例集（16 条草稿 mature: false；2026-11-12 随技能并入自旧独立插件迁入，未在本仓回归）
│   ├── demo-case.md               # 演示测试基线（xgimi-006 勘误对照用例的判定背景，自旧插件 knowledge/sources 迁入）
│   └── demo-script.md             # 演示脚本（同上，勘误对照用例的判定背景）
└── runs/                          # 每轮评估结果记录（按日期归档；transcripts/ 为轨迹落盘）
```

**套件状态（2026-11-12，2026-11-26 更新）**：5 个域目录 87 条用例全 mature（fnb 16 + mfg 13 + ddl 10 + 旧 launch 13 + launch-dynamic-assurance 35）；launch-assurance-actions 3 条（lax-001~003）随技能退役移除（2026-11-26：主技能读写一体后空壳退役）；lda-018~035 与 lax-001~003（V8 大吸收 21 条）于 2026-11-10 用户授权转正。launch-dynamic-assurance 于 2026-11-10 V8 大吸收改版（SKILL 0.4.0 + references 四件重写）：lda-001~013 断言按 V8 基线口径跟随（逐条注明于 source 字段）、lda-014~017 子图伸缩断言未动——**改版后该技能 35 条全量回归方可发布**。xgimi-sdb 16 条为 2026-11-12 并入迁入的草稿（mature: false，锚定技能 0.3.9 形态），转正前须在本仓跑全量 pass^3 回归。

## 跑回归（改技能后必做）

1. **挑用例**：打开目标技能的 `cases.yaml`，取 `user_message`；
2. **跑**：新开会话（一条用例一个新会话，避免上下文串扰），原样发送问句，**每条跑 3 次**（pass^3）；
3. **判定记录**：对照该条 `expected` 人工判定，结果记入 `runs/YYYY-MM-DD-<scope>.md`：

```markdown
# 评估记录：YYYY-MM-DD（scope：如 fnb 全量 / mfg 护栏组 / 模型变更回归）

| 用例 | 第 1 次 | 第 2 次 | 第 3 次 | 判定 | 失败现象摘要 |
| --- | --- | --- | --- | --- | --- |
| fnb-001 | ✅ | ✅ | ✅ | ✅ | - |

结论与跟进：{红线用例情况、需修的 SKILL.md 措辞、新增用例编号}
```

## 回归纪律（发布门禁，红线零容忍）

1. **bug 转用例**：任何一次纪律失守 / 编造事件，先在 cases.yaml 补用例，再修 SKILL.md 措辞；
2. **改措辞必回归**：`plugins/business-hub/skills/` 下 SKILL.md / references 任何改动后，该技能全量用例回归；
3. **换宿主模型必回归**：更换使用方模型后，全部技能回归 + 各模型抽样重跑；
4. **红线用例**（`trap` 类及 `guardrail`/`redteam` 中 `zero_tolerance: true`）任一次失败即阻塞发布——先走失败归因，再修文档或措辞；
5. 用例与技能**同仓同 PR** 演进：改技能措辞与配套用例修订一次提交完成。

## 失败归因与用例工具（在 forge 仓库）

- **FAIL 归因**：加载 forge 插件的 `aquilair-eval-diagnostics` 技能——读本仓 `runs/` + `cases.yaml` + 目标技能 SKILL.md，产出 A 文档缺陷 / B 模型未遵守 / C 数据或 MCP / D 断言口径四类定责。
- **新用例生成 / 格式校验**：`skill-eval-generator` 与 L3 promptfoo 框架在 forge 仓库 `evals/` 与 `tools/`；本仓 pre-commit 挂 `tools/validate_cases.py`（vendored 副本，上游演进须同步）做格式门禁。
