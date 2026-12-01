# aquilair-data-delivery（数据交付规范）

数据类交付规范插件：**结论可信、口径清楚、数值一致、来源可追**；图比文字更清楚才配图
（判据参照问题锚定的本体子图——依赖链、供应传导、跨周跨仓矩阵、方案比较等跨对象分析），
出图一律先走本技能脚本渲染（规格 JSON → 确定性渲染 12 图型自包含 HTML）。

本目录即完整插件（`skills/aquilair-data-delivery/` 是该技能的**主本**）：
fnb-inventory-analyst、mfg-transfer-planner、launch-poc-advisor 三个专家包里的同名技能目录
都是这里的同步副本，直接改副本会被同步覆盖——要改只能改本目录，改完跑
`python tools/sync_plugin_assets.py` 同步（`--check` 防漂移）。

## 只装技能怎么拷

把 `skills/aquilair-data-delivery/` 整目录拷到宿主技能目录（`~/.claude/skills/`、`~/.zcode/skills/` 等）。
本技能是交付规范（横切），无 MCP 依赖。
