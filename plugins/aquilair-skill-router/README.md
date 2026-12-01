# aquilair-skill-router（技能路由入口）

技能路由入口（使用端元技能）：复合 / 跨域业务问题先裁决「用哪些 Aquilair 技能、按什么顺序」
再干活，不直接回答业务问题；新技能接入走其路由表扩充接口（工厂侧技能
`aquilair-skill-authoring` / `aquilair-knowledge-wiki` 在 aquilair-skill-forge 插件，
未安装时路由如实指引，不手工代答）。

本目录即完整插件：`skills/aquilair-skill-router/` 是路由技能主本（无跨包副本），
`hooks/` 含 SessionStart 路由注入（`hooks.json`、`session-start.sh`、`bootstrap.md`），
随插件安装自动生效；不支持 hooks 的宿主自动退化为技能 description 触发，无副作用。

## 只装技能怎么拷

把 `skills/aquilair-skill-router/` 整目录拷到宿主技能目录（`~/.claude/skills/`、`~/.zcode/skills/` 等）。
无 MCP 依赖；hook 注入需插件方式安装（纯拷技能不带 hook）。
