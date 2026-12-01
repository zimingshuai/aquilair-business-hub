"""行为口径治理闸门：以 tools/principles.yaml 为单一事实源校验口径一致性。

主要 Input：tools/principles.yaml（口径锚点 / 影响面 / 禁词变体库）、
插件布局（tools/plugin_layout.py 同源发现）、git 仓库（P3 取最近 v* tag 与 diff）
与命令行参数（--impact <口径id> 列影响面清单）。
主要 Output：控制台中文巡检报告（====定界，逐口径 PASS/FAIL）+ 进程退出码——
锚点缺失、禁词残留或版本漂移即 1（不降级放行），供 pre-commit / CI 与
WorkBuddy install --check 挂闸。

检查项（口径 × 影响面双向扫描；立项背景与口径数据结构见 principles.yaml 文件头）：
  P0  结构性——yaml 缺失/结构非法/条目缺键、影响面文件不存在
  P1  正向——该口径全部锚点均不在影响面文件在场（口径被删或漂移）
  P2  反向——禁词变体（历史事故旧措辞）残留任一处
  P3  版本漂移（两级）——插件级：插件目录内容相对最近 v* tag 有变更而插件清单
      version 未严格升号；技能级：主本技能目录内容有变更而 SKILL.md 的
      metadata.version 未严格升号（副本不查；标签下不存在该插件/技能目录、
      或标签下无版本基线，视为新插件 / 首次登记，不要求升号）

零第三方库：principles.yaml 结构为本脚本自定义的固定两级嵌套，手写解析
（与 tools/lint_skills.py 同款零依赖纪律）——挂闸环境（pre-commit /
WorkBuddy refresh 链路）不必安装 PyYAML；P3 的 git 调用走 subprocess 标准库，
插件 / 主本技能发现与版本读取复用 tools/plugin_layout.py（全仓同源口径）。
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

try:
    # 直接执行本脚本（python tools/check_principles.py）时 tools/ 在 sys.path[0]
    from plugin_layout import discover_plugins, discover_skills, read_plugin_version, read_skill_version, read_skill_version_text
except ImportError:
    # 以 tools.check_principles 模块方式被导入时（如 tools/lint_skills.py 同款注入路径）
    from tools.plugin_layout import discover_plugins, discover_skills, read_plugin_version, read_skill_version, read_skill_version_text

# LEVEL_ERROR：问题级别——本闸门全部按 ERROR 处理（问题即阻断，无 WARN 放行）
LEVEL_ERROR = "ERROR"
# PRINCIPLES_YAML：口径数据文件（相对 hub 仓根，行为口径唯一事实源）
PRINCIPLES_YAML = Path("tools") / "principles.yaml"
# REQUIRED_KEYS：每条口径的必备键，缺失即 P0 结构性问题
REQUIRED_KEYS = ("anchors", "surfaces", "stale_variants")
# INDENT_PRINCIPLES / INDENT_ID / INDENT_KEY / INDENT_ITEM / INDENT_SUB / INDENT_SUB_ITEM：
# principles.yaml 各层级缩进列数（固定结构：顶层 -> 口径 id -> 键 -> 列表项 -> 对象
# 条目子键 -> 子键列表项），手写解析器据此分派
INDENT_PRINCIPLES, INDENT_ID, INDENT_KEY, INDENT_ITEM, INDENT_SUB, INDENT_SUB_ITEM = 0, 2, 4, 6, 8, 10
# VERSION_TAG_PREFIX：发版 tag 命名约定前缀（v<semver>），tag 版本 = tag 名去前缀
VERSION_TAG_PREFIX = "v"
# MANIFEST_VERSION_RE：插件清单内 "version": "x.y.z" 行的提取正则（读标签快照内清单用；
# 工作区清单的 version 走 plugin_layout.read_plugin_version 结构化读取）
MANIFEST_VERSION_RE = re.compile(r'"version"\s*:\s*"([^"]+)"')


# ===========一、口径数据加载与条目归一化==========
def _parse_principles_yaml(text: str) -> tuple[dict, list[str]]:
    """手写解析 principles.yaml 的固定结构（零第三方库，见文件头说明）。

    Args:
        text: yaml 文件全文。
    Returns:
        (口径字典 {口径id: {note?, anchors, stale_variants, surfaces}}，结构问题列表)
        ——surfaces 条目为字符串或 {path, anchors, stale_variants, note} 映射；
        遇到非约定缩进/游离行时收集问题（不抛异常，由 P0 兜底阻断）。
    """
    principles: dict = {}
    problems: list[str] = []
    # current_pid：当前口径 id；current_list_key：口径层当前打开的列表键
    # current_entry：对象型 surface 条目；entry_list_key：条目内当前打开的列表键
    current_pid: str | None = None
    current_list_key: str | None = None
    current_entry: dict | None = None
    entry_list_key: str | None = None
    for line_no, raw in enumerate(text.splitlines(), 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        content = raw.strip()
        # 列表项行：口径层（6 列）追加进当前列表；对象条目子列表（10 列）追加进条目
        if content.startswith("- ") or content == "-":
            item = content[1:].strip()
            if indent == INDENT_ITEM:
                if item.startswith("path:"):
                    # 对象型 surface 条目起始：- path: <路径>
                    current_entry = {"path": item.partition(":")[2].strip(), "anchors": [], "stale_variants": [], "note": ""}
                    if current_pid and current_list_key == "surfaces":
                        principles[current_pid]["surfaces"].append(current_entry)
                    else:
                        problems.append(f"P0 第 {line_no} 行：对象条目出现在非 surfaces 列表下")
                    entry_list_key = None
                elif current_pid and current_list_key:
                    principles[current_pid][current_list_key].append(item)  # 字符串条目
                    current_entry = None
                else:
                    problems.append(f"P0 第 {line_no} 行：列表项无归属口径/键")
            elif indent == INDENT_SUB_ITEM and current_entry is not None and entry_list_key:
                current_entry[entry_list_key].append(item)
            else:
                problems.append(f"P0 第 {line_no} 行：非约定缩进的列表项（{indent} 列）")
            continue
        # 键行：按第一个 ASCII 冒号切键值（note 文本内的中文冒号不受影响）
        key, _, value = content.partition(":")
        key, value = key.strip(), value.strip()
        if indent == INDENT_PRINCIPLES:
            if key != "principles":
                problems.append(f"P0 第 {line_no} 行：非约定顶层键 {key!r}（仅允许 principles）")
            current_pid, current_list_key, current_entry = None, None, None
        elif indent == INDENT_ID:
            current_pid, current_list_key, current_entry = key, None, None
            principles.setdefault(current_pid, {})
        elif indent == INDENT_KEY:
            if current_pid is None:
                problems.append(f"P0 第 {line_no} 行：口径键出现在任何口径 id 之前")
                continue
            if value:
                principles[current_pid][key] = value  # note 单行文本
            else:
                principles[current_pid][key] = []  # anchors/stale_variants/surfaces 列表
                current_list_key = key
            current_entry = None
        elif indent == INDENT_SUB and current_entry is not None:
            if value:
                current_entry[key] = value  # 条目内 note 单行文本
            else:
                current_entry[key] = current_entry.get(key) or []
                entry_list_key = key
        else:
            problems.append(f"P0 第 {line_no} 行：非约定缩进的键行（{indent} 列）")
    return principles, problems


def load_principles(repo_root: Path) -> tuple[dict, list[str]]:
    """加载并做结构校验 principles.yaml。

    Args:
        repo_root: hub 仓根目录路径。
    Returns:
        (口径字典 {口径id: 口径配置}，结构性问题列表)——yaml 缺失或结构非法时
        口径字典为空字典，问题列表非空，由调用方按 P0 阻断。
    """
    yaml_path = repo_root / PRINCIPLES_YAML
    if not yaml_path.is_file():
        return {}, [f"P0 口径数据缺失 {yaml_path}（唯一事实源被删/移动？）"]
    principles, problems = _parse_principles_yaml(yaml_path.read_text(encoding="utf-8"))
    if not principles:
        return {}, problems or [f"P0 {PRINCIPLES_YAML} 未解析到任何口径"]
    for pid, spec in principles.items():
        if not isinstance(spec, dict):
            problems.append(f"P0 口径 {pid} 配置非映射（{type(spec).__name__}）")
            continue
        for key in REQUIRED_KEYS:
            if not spec.get(key):
                problems.append(f"P0 口径 {pid} 缺键或为空：{key}")
    return principles, problems


def normalize_surface(spec: str | dict, pid: str) -> dict:
    """把 surfaces 条目（字符串或对象）归一化为统一形态。

    Args:
        spec: yaml 中单条 surface——字符串（相对仓根路径）或含 path/anchors/
            stale_variants/note 的对象（提供即整体替换默认，见 yaml 头注释）。
        pid: 所属口径 id（错误提示定位用）。
    Returns:
        归一化条目 {path, anchors, stale_variants, note}——anchors/stale_variants
        为 None 表示未适配（沿用口径默认）。
    """
    if isinstance(spec, str):
        return {"path": spec, "anchors": None, "stale_variants": None, "note": ""}
    # path 键缺失时占位空串，由文件存在性检查报 P0
    return {
        "path": str(spec.get("path", "")),
        "anchors": list(spec["anchors"]) if spec.get("anchors") else None,
        "stale_variants": list(spec["stale_variants"]) if spec.get("stale_variants") else None,
        "note": str(spec.get("note", "")),
    }


# ===========二、口径校验==========
def check_principle(
    pid: str,
    spec: dict,
    repo_root: Path,
) -> list[tuple[str, str, str]]:
    """对单条口径执行全部影响面的正向锚点 + 反向禁词扫描。

    Args:
        pid: 口径 id。
        spec: 该口径配置（note / anchors / surfaces / stale_variants）。
        repo_root: hub 仓根目录路径。
    Returns:
        问题元组列表 (级别, 检查项编号, 中文说明)，无问题时为空列表。
    """
    issues: list[tuple[str, str, str]] = []
    #   1. 影响面条目归一化（对象条目整体替换默认锚点/禁词）
    entries = [normalize_surface(s, pid) for s in spec["surfaces"]]
    for entry in entries:
        # anchors / stale：本面生效的锚点与禁词（适配覆盖或口径默认）
        anchors = entry["anchors"] or list(spec["anchors"])
        stale = entry["stale_variants"] or list(spec["stale_variants"])
        rel = entry["path"] or "<空路径>"
        surface_path = Path(entry["path"])
        file_path = surface_path if surface_path.is_absolute() else repo_root / surface_path
        if not file_path.is_file():
            issues.append((LEVEL_ERROR, "P0", f"{pid}｜{rel} 影响面文件不存在"))
            continue
        text = file_path.read_text(encoding="utf-8")
        #   2. P1 正向：任一锚点在场即合格，全缺即口径漂移
        # anchor_hint：锚点清单的展示串（报错时指明应回写哪些措辞）
        if not any(anchor in text for anchor in anchors):
            anchor_hint = " / ".join(anchors)
            issues.append((LEVEL_ERROR, "P1", f"{pid}｜{rel} 锚点缺失：任一锚点均不在场（{anchor_hint}）——口径被删或漂移，按 yaml 现行口径回写"))
        #   3. P2 反向：禁词变体（历史事故旧措辞）残留任一处即违规
        for variant in stale:
            if variant in text:
                issues.append((LEVEL_ERROR, "P2", f"{pid}｜{rel} 禁词残留：{variant!r}——历史事故旧措辞回潮，按 yaml 现行口径改写"))
    return issues


# ===========三、版本漂移巡检（P3）==========
def _run_git(repo_root: Path, args: list[str]) -> tuple[int, str] | None:
    """在仓根执行 git 子命令并捕获 stdout。

    Args:
        repo_root: hub 仓根目录路径（git 工作目录）。
        args: git 子命令参数列表（如 ["tag", "--list", "v*"]）。
    Returns:
        (退出码, stdout 文本)；git 可执行文件不存在（OSError）时返回 None，
        由调用方按「检测失败即阻断」报 P3，不降级放行。
    """
    try:
        proc = subprocess.run(
            ["git", *args], cwd=repo_root, capture_output=True, text=True,
            encoding="utf-8", errors="replace",
        )
    except OSError:
        return None
    return proc.returncode, proc.stdout


def _git_show(repo_root: Path, tag: str, rel_path: str) -> str | None:
    """读取标签快照内的文件内容（正斜杠仓库相对路径）。

    Args:
        repo_root: hub 仓根目录路径（git 工作目录）。
        tag: 基线标签名（如 v0.7.3）。
        rel_path: 标签内的文件路径（正斜杠，仓库根相对）。
    Returns:
        文件内容文本；路径在标签下不存在或 git 失败时返回 None。
    """
    result = _run_git(repo_root, ["show", f"{tag}:{rel_path}"])
    if result is None or result[0] != 0:
        return None
    return result[1]


def _changed_files(repo_root: Path, tag: str, rel_dir: str) -> list[str] | None:
    """计算标签到工作树（含未提交改动）在指定目录内的变更文件清单。

    Args:
        repo_root: hub 仓根目录路径（git 工作目录）。
        tag: 基线标签名。
        rel_dir: 目录路径（仓库根相对，以 / 结尾做 pathspec 前缀限定）。
    Returns:
        变更文件路径列表（空列表 = 无变更）；git diff 失败时返回 None（阻断）。
    """
    result = _run_git(repo_root, ["diff", "--name-only", tag, "--", rel_dir])
    if result is None or result[0] != 0:
        return None
    return [line.strip() for line in result[1].splitlines() if line.strip()]


def _parse_version_tuple(version: str) -> tuple[int, ...] | None:
    """把 x.y.z 版本号解析为可比较的整数元组。

    Args:
        version: 版本号字符串。
    Returns:
        (x, y, z) 整数元组；形态非法时返回 None。
    """
    parts = version.split(".")
    if len(parts) != 3:
        return None
    try:
        return tuple(int(part) for part in parts)
    except ValueError:
        return None


def check_version_drift(repo_root: Path) -> tuple[list[tuple[str, str, str]], list[str]]:
    """P3 两级版本漂移巡检：插件级 + 技能级（主本），内容变更必严格升号。

    插件集合与主本技能集合由 tools/plugin_layout.py 同源发现；对每个插件取
    `<插件>/.zcode-plugin/plugin.json` 的 version、对每个主本技能取 SKILL.md 的
    metadata.version，与最近 v* 标签下的同名版本按 x.y.z 元组比较。标签下不存在
    该插件目录 / 该技能目录（或无版本基线）视为新插件 / 首次登记，不要求升号。

    Args:
        repo_root: hub 仓根目录路径。
    Returns:
        (问题元组列表 [(ERROR, P3, 中文说明)]，正文行列表)——正文行含基线 tag 与
        逐插件 / 逐技能判定说明，无条件打印；无任何 v* tag 时问题列表为空、正文为
        容错提示（首跑前不计错误）；git 不可用或 diff 失败按检测失败报 P3 不降级。
    """
    errors: list[tuple[str, str, str]] = []
    lines: list[str] = []
    #   1. 取最近 v* tag（版本号降序首个 = 最新发版锚点；无 tag 首跑前容错）
    tag_result = _run_git(repo_root, ["tag", "--list", f"{VERSION_TAG_PREFIX}*", "--sort=-v:refname"])
    if tag_result is None:
        return [(LEVEL_ERROR, "P3", "版本漂移检测失败：git 不可用（检测失败即阻断，不降级放行）")], []
    tags = [line.strip() for line in tag_result[1].splitlines() if line.strip()]
    if not tags:
        return [], ["[提示] 未发现 v* 版本 tag——首次发版打 tag 后本检查自动生效（首跑前容错，不计错误）"]
    latest_tag = tags[0]
    lines.append(f"基线 tag {latest_tag}")

    #   2. 插件级：插件目录内容有变 -> 清单 version 必须严格大于标签下同名插件版本
    for plugin in discover_plugins(repo_root):
        # current_version：当前插件清单版本（版本闸门前提，缺失即报错）
        current_version = read_plugin_version(repo_root / plugin)
        if current_version is None:
            errors.append((LEVEL_ERROR, "P3", f"插件 {plugin} 清单缺失或无 version 字段：{plugin}/.zcode-plugin/plugin.json（版本闸门前提）"))
            lines.append(f"[插件] {plugin}: 清单版本缺失")
            continue
        changed = _changed_files(repo_root, latest_tag, f"{plugin}/")
        if changed is None:
            errors.append((LEVEL_ERROR, "P3", f"版本漂移检测失败：git diff {latest_tag} -- {plugin}/ 异常（检测失败即阻断，不降级放行）"))
            continue
        # tag_version：标签下同名插件的清单版本；标签下无该插件目录即新插件
        tag_manifest = _git_show(repo_root, latest_tag, f"{plugin}/.zcode-plugin/plugin.json")
        matched = MANIFEST_VERSION_RE.search(tag_manifest) if tag_manifest is not None else None
        tag_version = matched.group(1) if matched else None
        if tag_version is None:
            lines.append(f"[插件] {plugin}: 新插件（标签下无该插件目录），当前版本 {current_version}，不要求升号")
            continue
        if not changed:
            lines.append(f"[插件] {plugin}: {current_version}（内容相对基线无变更）")
            continue
        current_tuple = _parse_version_tuple(current_version)  # 当前版本元组
        tag_tuple = _parse_version_tuple(tag_version)  # 基线版本元组
        if current_tuple is None or tag_tuple is None:
            errors.append((LEVEL_ERROR, "P3", f"插件 {plugin} 版本形态非法：基线 {tag_version!r} / 当前 {current_version!r}（须 x.y.z）"))
            continue
        if current_tuple <= tag_tuple:
            errors.append((LEVEL_ERROR, "P3", f"插件 {plugin} 内容已变更但版本未升：基线 tag {latest_tag} 下版本 {tag_version}，当前版本 {current_version}（须严格大于 {tag_version}）"))
            lines.append(f"[插件] {plugin}: {tag_version} -> {current_version}（内容有变，版本未升，违规）")
        else:
            lines.append(f"[插件] {plugin}: {tag_version} -> {current_version}（内容有变，已升号）")

    #   3. 技能级：主本技能目录内容有变 -> SKILL.md 的 metadata.version 必须严格升号
    for entry in discover_skills(repo_root):
        skill_rel = f"{entry.plugin}/skills/{entry.name}"  # 技能目录的仓库相对路径
        current_version = read_skill_version(entry.path / "SKILL.md")
        if current_version is None:
            errors.append((LEVEL_ERROR, "P3", f"技能 {skill_rel} SKILL.md 缺 metadata.version（技能版本闸门前提）"))
            lines.append(f"[技能] {skill_rel}: 版本缺失")
            continue
        changed = _changed_files(repo_root, latest_tag, f"{skill_rel}/")
        if changed is None:
            errors.append((LEVEL_ERROR, "P3", f"版本漂移检测失败：git diff {latest_tag} -- {skill_rel}/ 异常（检测失败即阻断，不降级放行）"))
            continue
        # tag_version：标签下该技能 SKILL.md 的 metadata.version；标签下无该技能
        # 目录或无版本字段即首次登记（目录重构后技能落新位置亦属此类）
        tag_text = _git_show(repo_root, latest_tag, f"{skill_rel}/SKILL.md")
        tag_version = read_skill_version_text(tag_text) if tag_text is not None else None
        if tag_version is None:
            lines.append(f"[技能] {skill_rel}: 首次登记版本 {current_version}（标签下无版本基线，不要求升号）")
            continue
        if not changed:
            lines.append(f"[技能] {skill_rel}: {current_version}（内容相对基线无变更）")
            continue
        current_tuple = _parse_version_tuple(current_version)  # 当前版本元组
        tag_tuple = _parse_version_tuple(tag_version)  # 基线版本元组
        if current_tuple is None or tag_tuple is None:
            errors.append((LEVEL_ERROR, "P3", f"技能 {skill_rel} 版本形态非法：基线 {tag_version!r} / 当前 {current_version!r}（须 x.y.z）"))
            continue
        if current_tuple <= tag_tuple:
            errors.append((LEVEL_ERROR, "P3", f"技能 {skill_rel} 内容已变更但版本未升：基线 tag {latest_tag} 下版本 {tag_version}，当前版本 {current_version}（须严格大于 {tag_version}）"))
            lines.append(f"[技能] {skill_rel}: {tag_version} -> {current_version}（内容有变，版本未升，违规）")
        else:
            lines.append(f"[技能] {skill_rel}: {tag_version} -> {current_version}（内容有变，已升号）")
    return errors, lines


# ===========四、报告输出与集成入口==========
def run_principles_check(repo_root: Path) -> int:
    """执行全量口径巡检，打印中文报告并返回退出码（lint_skills 集成与 CLI 共用）。

    Args:
        repo_root: hub 仓根目录路径。
    Returns:
        进程退出码：存在任何问题为 1，否则为 0。
    """
    principles, struct_problems = load_principles(repo_root)
    print("====行为口径巡检（principles.yaml 单一事实源）====")
    # per_principle：逐口径问题列表（P0 结构问题独立成节，不挂在任何口径下）
    per_principle: list[tuple[str, list[tuple[str, str, str]]]] = []
    for pid in sorted(principles):
        spec = principles[pid]
        if any(not spec.get(key) for key in REQUIRED_KEYS):
            continue  # 缺键口径已在结构问题中报 P0，跳过扫描避免二次崩溃
        per_principle.append((pid, check_principle(pid, spec, repo_root)))
    error_total = 0
    for pid, issues in per_principle:
        if not issues:
            note = str(principles[pid].get("note", "")).split("——")[0]
            print(f"[PASS] {pid}（{note}）")
            continue
        print(f"[FAIL] {pid}")
        for level, code, message in issues:
            print(f"  ❌ [{level}][{code}] {message}")
            error_total += 1
    if struct_problems:
        print("[FAIL] 结构")
        for message in struct_problems:
            print(f"  ❌ [{LEVEL_ERROR}][P0] {message}")
            error_total += 1
    # P3 节：两级版本漂移巡检（横切检查，独立于口径条目；问题计入 ERROR 阻断，不降级）
    drift_errors, drift_lines = check_version_drift(repo_root)
    print("====版本漂移巡检（P3：内容变更必 bump，插件级 + 技能级）====")
    for line in drift_lines:
        print(f"  {line}")
    if drift_errors:
        print("[FAIL] P3 版本漂移")
        for level, code, message in drift_errors:
            print(f"  ❌ [{level}][{code}] {message}")
            error_total += 1
    else:
        print("[PASS] P3 版本锚定")
    pass_total = sum(1 for _, issues in per_principle if not issues)
    verdict = "不通过（须修复后交付）" if error_total else "通过"
    print(f"====口径巡检汇总====: 口径 {len(per_principle) or len(struct_problems)} 条（PASS {pass_total}） | ERROR {error_total} | 结论：{verdict}")
    return 1 if error_total else 0


def print_impact(pid: str, repo_root: Path) -> int:
    """打印指定口径的影响面清单（改版 checklist 用）。

    Args:
        pid: 口径 id（须存在于 yaml）。
        repo_root: hub 仓根目录路径。
    Returns:
        进程退出码：口径不存在为 1，否则为 0。
    """
    principles, struct_problems = load_principles(repo_root)
    for message in struct_problems:
        print(f"  ❌ [{LEVEL_ERROR}][P0] {message}")
    if pid not in principles:
        print(f"====影响面清单：{pid} 不存在（可选口径：{' / '.join(sorted(principles))}）====")
        return 1
    spec = principles[pid]
    print(f"====影响面清单：{pid}（{spec.get('note', '')}）====")
    for raw in spec["surfaces"]:
        entry = normalize_surface(raw, pid)
        # adapted：对象条目标注适配锚点，改版时按适配措辞同步
        adapted = f"（适配锚点：{' / '.join(entry['anchors'])}）" if entry["anchors"] else ""
        print(f"  {adapted} {entry['path']}")
    print("改版 checklist：先改 tools/principles.yaml 口径定义，再逐面同步措辞，最后跑 hub lint_skills.py 与 WorkBuddy install --check 双端闸门")
    return 0


# ===========五、命令行入口==========
def main(argv: list[str] | None = None) -> int:
    """CLI 入口：默认全量巡检；--impact 列影响面清单。

    Args:
        argv: 命令行参数（缺省取 sys.argv[1:]）。
    Returns:
        进程退出码：巡检有问题或口径 id 不存在为 1，否则为 0。
    """
    parser = argparse.ArgumentParser(description="行为口径治理闸门（principles.yaml 单一事实源）")
    parser.add_argument("--impact", metavar="口径ID", help="列出该口径的影响面清单（改版 checklist 用），不执行巡检")
    args = parser.parse_args(argv)
    repo_root = Path(__file__).resolve().parent.parent
    if args.impact:
        return print_impact(args.impact, repo_root)
    return run_principles_check(repo_root)


if __name__ == "__main__":
    sys.exit(main())
