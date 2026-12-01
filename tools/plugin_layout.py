"""插件布局共用模块：插件发现、主本技能发现与版本读取（全仓门禁同源口径）。

主要 Input：仓库根目录路径（tools/ 下调用方取脚本上一级）。
主要 Output：插件目录的仓库相对路径列表、主本技能条目（插件相对路径/技能名/技能目录路径）、
技能 SKILL.md 的 metadata.version 读取（路径版与文本版）与插件清单 version 读取，
以及插件位置唯一事实源（release-publish.json 的 install.packages_source）读取。

技能发现规则全仓只写这一遍（被 lint_skills / run_infra_tests / pack_skill /
check_principles / validate_manifests / pack_workbuddy 共用，不许各写一遍）：
  1. 插件位置唯一事实源 = release-publish.json 的 install.packages_source.dir
     （仓库相对目录；"." 表示仓库根）——插件在哪个目录下全仓只在这里声明；
  2. 插件 = 事实源目录下含 .zcode-plugin/plugin.json 的子目录，隐藏目录忽略，
     其余子目录报错指名（该目录下只应有插件）；
  3. 主本技能 = 各插件 skills/ 下的普通子目录，排除 sync_plugin_assets.py
     同步项表中作为副本目标的技能路径（副本与主本同源，不参与技能发现）；
  4. 技能版本 = SKILL.md frontmatter 的 metadata.version（x.y.z，零第三方依赖，
     手写解析 frontmatter 缩进块，写法与 check_principles.py 同款纪律）。
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

try:
    # 直接执行本脚本（python tools/plugin_layout.py）时 tools/ 在 sys.path[0]
    from sync_plugin_assets import SYNC_PAIRS
except ImportError:
    # 以 tools.plugin_layout 模块方式被导入时（tests/run_infra_tests.py 等注入仓库根路径）
    from tools.sync_plugin_assets import SYNC_PAIRS

# ZCODE_MANIFEST_REL：插件清单相对路径——事实源目录子目录含此文件即插件（发现的唯一判定标记）
ZCODE_MANIFEST_REL = Path(".zcode-plugin") / "plugin.json"
# RELEASE_PUBLISH_REL：发布配置相对路径——插件位置唯一事实源（install.packages_source）所在文件
RELEASE_PUBLISH_REL = Path("release-publish.json")
# VERSION_PATTERN：x.y.z 版本形态（技能 metadata.version 与插件清单 version 共用）
VERSION_PATTERN = re.compile(r"^\d+\.\d+\.\d+$")

# _COPY_SKILL_PATHS：同步项表中作为副本目标的技能目录路径集合（正斜杠形态，仓库根相对）
# ——副本与主本同源由 sync 脚本维护，不参与技能发现；单一事实源是
# sync_plugin_assets.SYNC_PAIRS，此处只过滤不另维护一份清单（判定：倒数第二段
# 是 skills 即技能目录形态，不写死插件根目录层级）
_COPY_SKILL_PATHS: set[str] = {
    dst.as_posix()
    for _, dst in SYNC_PAIRS
    if len(dst.parts) >= 3 and dst.parts[-2] == "skills"
}


@dataclass(frozen=True)
class SkillEntry:
    """主本技能条目。

    Input:
        plugin: 技能所在插件的仓库相对路径（如 plugins/<目录名>，随事实源 dir 变化）。
        name: 技能目录名（应与 SKILL.md frontmatter 的 name 一致）。
        path: 技能目录绝对路径。
    对外能力:
        skills_dir 属性给出所在 skills 目录（分发 zip 的落位目录）。
    """

    plugin: str   # 技能所在插件的仓库相对路径（正斜杠）
    name: str     # 技能目录名
    path: Path    # 技能目录绝对路径

    @property
    def skills_dir(self) -> Path:
        """技能所在的 skills 目录（打包产物 zip 的落位目录）。"""
        return self.path.parent


# ===========一、插件位置事实源与插件/主本技能发现==========
def read_packages_source(repo_root: Path) -> tuple[str, list[str]]:
    """读取插件位置唯一事实源：release-publish.json 的 install.packages_source。

    Args:
        repo_root: 仓库根目录。
    Returns:
        (dir 原始字符串, non_package_dirs 目录名列表)——dir 为仓库相对目录
        （"." 表示仓库根）；non_package_dirs 为发布链可选键，缺失按空列表。
    Raises:
        RuntimeError: 配置文件缺失、JSON 非法或 dir 键缺失/非字符串
            （事实源缺失即阻断，全仓插件发现失去锚点，不降级）。
    """
    config_path = repo_root / RELEASE_PUBLISH_REL
    if not config_path.is_file():
        raise RuntimeError(f"发布配置缺失（插件位置唯一事实源）: {config_path}")
    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"发布配置 JSON 解析失败: {config_path}: {exc}") from exc
    source = config.get("install", {}).get("packages_source", {})
    source_dir = source.get("dir")
    if not isinstance(source_dir, str) or not source_dir:
        raise RuntimeError(f"发布配置缺 install.packages_source.dir（插件位置唯一事实源）: {config_path}")
    # non_package_dirs：不打安装包的目录登记（发布链可选键，供打包发现跳过）
    non_package_dirs = source.get("non_package_dirs", [])
    if not isinstance(non_package_dirs, list) or not all(isinstance(item, str) for item in non_package_dirs):
        raise RuntimeError(f"发布配置 install.packages_source.non_package_dirs 须为字符串数组: {config_path}")
    return source_dir, list(non_package_dirs)


def resolve_packages_source_root(repo_root: Path) -> Path:
    """把事实源 dir 解析为插件根目录的绝对路径。

    Args:
        repo_root: 仓库根目录。
    Returns:
        插件根目录绝对路径（dir 为 "." 时即仓库根，否则 repo_root / dir）。
    Raises:
        RuntimeError: 事实源读取失败（见 read_packages_source）。
    """
    source_dir, _ = read_packages_source(repo_root)
    # dir == "." 约定为仓库根本身，避免 repo_root / "." 产生冗余路径段
    return repo_root if source_dir == "." else repo_root / source_dir


def discover_plugins(repo_root: Path) -> list[str]:
    """发现插件目录的仓库相对路径列表（事实源目录下含 .zcode-plugin/plugin.json 的子目录）。

    Args:
        repo_root: 仓库根目录。
    Returns:
        插件目录的仓库相对 posix 路径列表（如 plugins/fnb-inventory-analyst，
        dir 为 "." 时即裸目录名），按目录名排序；隐藏目录（. 开头）忽略。
        调用方直接以此拼仓库内路径 / git pathspec / 标签内路径。
    Raises:
        RuntimeError: 事实源 dir 指向的目录不存在，或其下存在既非插件
            （缺 .zcode-plugin/plugin.json）也非隐藏目录的子目录——该目录下
            只应有插件，混杂即配置或布局错误，报错指名不静默跳过。
    """
    plugins_root = resolve_packages_source_root(repo_root)
    if not plugins_root.is_dir():
        raise RuntimeError(f"事实源 install.packages_source.dir 指向的目录不存在: {plugins_root}")
    # prefix：仓库相对前缀（dir 为 "." 时为空串，发现结果即裸目录名）
    prefix = "" if plugins_root == repo_root else plugins_root.relative_to(repo_root).as_posix()
    plugins: list[str] = []
    for entry in sorted(plugins_root.iterdir()):
        # 隐藏目录与文件跳过；插件判定标记 = 子目录下的 .zcode-plugin/plugin.json
        if not entry.is_dir() or entry.name.startswith("."):
            continue
        rel = f"{prefix}/{entry.name}" if prefix else entry.name
        if (entry / ZCODE_MANIFEST_REL).is_file():
            plugins.append(rel)
        else:
            raise RuntimeError(
                f"事实源目录下的子目录既不是插件（缺 {ZCODE_MANIFEST_REL.as_posix()}）"
                f"也不是隐藏目录（该目录下只应有插件）: {rel}")
    return plugins


def discover_skills(repo_root: Path) -> list[SkillEntry]:
    """发现全部主本技能（各插件 skills/ 下的子目录，副本与隐藏目录排除）。

    Args:
        repo_root: 仓库根目录。
    Returns:
        主本技能条目列表（按插件相对路径、技能名排序）；同步副本路径（_COPY_SKILL_PATHS）
        不在其中——副本由 sync_plugin_assets.py 维护，不参与技能发现与门禁。
    """
    entries: list[SkillEntry] = []
    for plugin in discover_plugins(repo_root):
        # plugin 为仓库相对路径（如 plugins/<P>），repo_root 相接即技能根目录
        skills_root = repo_root / plugin / "skills"
        if not skills_root.is_dir():
            continue
        for entry in sorted(skills_root.iterdir()):
            # 非目录（如打包产物 zip）与隐藏目录跳过；同步副本路径跳过
            if not entry.is_dir() or entry.name.startswith("."):
                continue
            if f"{plugin}/skills/{entry.name}" in _COPY_SKILL_PATHS:
                continue
            entries.append(SkillEntry(plugin=plugin, name=entry.name, path=entry))
    return entries


# ===========二、版本读取==========
def read_skill_version_text(skill_md_text: str) -> str | None:
    """从 SKILL.md 全文解析 frontmatter 的 metadata.version（零第三方依赖）。

    Args:
        skill_md_text: SKILL.md 全文。
    Returns:
        版本号字符串（去引号）；无 frontmatter、无 metadata 块或无 version 行时
        返回 None。
    """
    if not skill_md_text.startswith("---"):
        return None
    # parts：以 --- 切分，第 2 段即 frontmatter 原文（首对 --- 之间）
    parts = skill_md_text.split("---", 2)
    if len(parts) < 3:
        return None
    # in_metadata：当前是否处于 frontmatter 的 metadata 缩进块内
    in_metadata = False
    for line in parts[1].splitlines():
        if not line.strip():
            continue
        if line.startswith((" ", "\t")):
            #   1. metadata 块内的缩进行：找 version 键（值允许带引号）
            if in_metadata:
                key, _, value = line.strip().partition(":")
                if key.strip() == "version":
                    return value.strip().strip('"').strip("'") or None
            continue
        #   2. 顶层键行：进入/离开 metadata 块（行内联非空值不是映射形态，不算进入）
        key, _, inline_value = line.partition(":")
        in_metadata = key.strip() == "metadata" and not inline_value.strip()
    return None


def read_skill_version(skill_md: Path) -> str | None:
    """读取技能 SKILL.md 文件的 metadata.version。

    Args:
        skill_md: SKILL.md 文件路径。
    Returns:
        版本号字符串；文件缺失或无版本字段时返回 None。
    """
    if not skill_md.is_file():
        return None
    return read_skill_version_text(skill_md.read_text(encoding="utf-8"))


def read_plugin_version(plugin_dir: Path) -> str | None:
    """读取插件 .zcode-plugin/plugin.json 清单的 version 字段。

    Args:
        plugin_dir: 插件目录路径。
    Returns:
        版本号字符串；清单缺失、JSON 非法或无 version 字段时返回 None。
    """
    manifest_path = plugin_dir / ZCODE_MANIFEST_REL
    if not manifest_path.is_file():
        return None
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None
    version = manifest.get("version")
    return version if isinstance(version, str) else None


# ===========三、模块调试入口==========
if __name__ == "__main__":
    # repo_root：仓库根（脚本位于 tools/ 下，取上一级）
    repo_root = Path(__file__).resolve().parent.parent
    # source_dir / plugins / skill_entries：自验观察——事实源 dir、发现的插件与主本技能及其版本基线
    source_dir, non_package_dirs = read_packages_source(repo_root)
    plugins = discover_plugins(repo_root)
    print(f"====插件布局自验====: 事实源 dir={source_dir!r}, non_package_dirs={non_package_dirs}")
    print(f"插件 {len(plugins)} 个: {plugins}")
    print(f"同步副本技能路径（不参与发现）: {sorted(_COPY_SKILL_PATHS)}")
    for skill_entry in discover_skills(repo_root):
        version = read_skill_version(skill_entry.path / "SKILL.md")  # 该技能的 metadata.version
        print(f"  [{skill_entry.plugin}] {skill_entry.name} @ {version}")
