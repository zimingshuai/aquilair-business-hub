---
name: aquilair-reflow
description: Aquilair 技能改动回传（元技能）。Use when 同事（无 Git 习惯、宿主 WorkBuddy）说「我改了专家的技能内容 / 帮我把改动打包发回 / 收集我的修改 / 改动先收一下免得升级丢」等，要把本机 Aquilair 专家的技能改动打包成回流 zip 时使用——执行技能自带脚本 collect_skill_changes.py 收集已安装专家的技能文件（SKILL.md / references / scripts）打包为 skill-changes-*.zip，把 zip 完整路径告诉用户，由用户通过飞书发给维护者 字帅。not for 修改技能内容本身（本技能只打包不改动）、执行任何 git 操作、联网上传、替用户发送消息；维护者侧的改动合入与发版也不属于本技能。
license: Proprietary — Aquilair 内部分发，仅限公司内网使用
metadata:
  version: "1.0.0"
---

# 技能改动回传（Reflow）

> 同事在 WorkBuddy 里直接修改本机 Aquilair 专家的技能副本（SKILL.md / references / scripts），
> 改动只存在于本机；**升级专家会覆盖本地改动**——本技能是「升级前的最后一道动作」：
> 一键把改动收集打包成回流 zip，由同事通过飞书发给维护者 字帅 合入。

## 可用脚本

- `scripts/collect_skill_changes.py`：收集本机已安装 Aquilair 专家（清单内置）运行时目录
  `skills/` 下全部文件（排除构建缓存与字节码），打包为 `skill-changes-YYYYMMDD-HHMMSS.zip`
  （含 `manifest.json` sha256 指纹清单 + `payload/<专家名>/skills/<技能名>/` 全量文件）。
  默认输出到当前用户桌面，`--out` 可指定其他目录；`--all` 收集全部已安装插件
  （默认只收集 Aquilair 专家清单，须用户明确要求才用）。调用方式：

```bash
python "<本技能目录>/scripts/collect_skill_changes.py" [--out <目录>] [--all]
```

## 操作流程（四步）

1. **先确认，并提示时序纪律**：向用户确认要收集本机 Aquilair 专家的技能改动；确认时
   必须提醒——**收集之后、维护者合入之前，不要升级专家**（升级会覆盖本地改动）。
2. **执行脚本**：按上节命令运行（默认收集全部清单内专家；同事机通常没装 Python，
   用 WorkBuddy 自带解释器运行）。
3. **结果转述**：
   - 成功：把控制台 `====打包完成====` 后的 zip **完整路径原样告诉用户**，
     并请用户把该 zip 通过飞书发给 **字帅**。
   - 失败：把控制台 `====收集失败====` 的提示**原文原样转述给用户**，不改口、
     不重试掩盖、不降级。
4. **输出位置**：默认输出到当前用户桌面；用户要求换位置时加 `--out <目录>` 指定。

## 回流包里有什么

- `payload/<专家名>/skills/<技能名>/`：同事本机技能目录的全量文件（改没改都在，
  以本机现状为准）；构建缓存（`__pycache__` / `.pyc` / `.meta-cache`）不参与回流。
- `manifest.json`：收集时间与每个文件的 sha256 指纹，供维护者逐文件核对一致性。
- 维护者把 payload 内容对照合入业务仓后，随下一版专家包发回，同事升级即获得改动。

## 不做清单（硬边界）

- 不修改任何技能内容——本技能只读收集，技能改动只发生在用户与各业务专家的对话里。
- 不执行任何 git 命令——同事机无 git 环境，回流靠 zip + 飞书人工合入。
- 不联网上传——zip 只落本机，发送动作由用户自己完成。
- 不替用户发送消息——飞书发送是用户的手动动作。
