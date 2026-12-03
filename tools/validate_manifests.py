"""插件清单与市场清单校验：插件位置事实源目录（release-publish.json 的 install.packages_source.dir）
下每个含 `.zcode-plugin/plugin.json` 的子目录视为插件，校验插件清单、两份市场清单与技能版本的一致性。

主要 Input：仓库根目录布局（脚本位于 tools/ 下自动取上级为仓库根；插件位置走
tools/plugin_layout.py 的事实源读取），含各插件的 `.zcode-plugin/plugin.json`、
`.codebuddy-plugin/plugin.json`（可选）、仓库根 `marketplace.json`（ZCode 市场清单）与
`.codebuddy-plugin/marketplace.json`（WorkBuddy 市场清单），以及各主本技能的 SKILL.md。
主要 Output：中文校验结果打印；全部通过退出码 0，任一不符退出码 1。

校验规则（与目标结构一致）：
  1. 插件清单 name 必须等于所在目录名；
  2. 插件清单 version 必须匹配 x.y.z 形态；
  3. 有 `.codebuddy-plugin/plugin.json` 时，两清单的 name、version 必须一致；
  4. 市场 `marketplace.json` 中恰有一条同名条目，其 source 等于
     `./<插件仓库相对路径>`（如 ./plugins/<目录名>）、version 一致；
  5. 市场里不得有找不到对应插件目录的条目；
  6. 每个主本技能的 SKILL.md 必须带 metadata.version 且匹配 x.y.z 形态
     （主本发现与版本读取复用 tools/plugin_layout.py，副本不查）；
  7. 两份市场清单逐条断言（两宿主各自落位后的结构规格）：
     (a) 文件与顶层字段齐全：根 `marketplace.json` 必须有 name、version、description、
         description_i18n（含 en、zh-CN）、owner（含 name、email、url）、plugins（非空数组）；
         `.codebuddy-plugin/marketplace.json` 必须有 name、description、owner（含 name、email）、
         plugins（非空数组）；
     (b) 条目字段齐全：每条目必须有 name、source、displayName、displayName_i18n、description、
         description_i18n、version、author（含 name、email）、homepage、repository、license、
         keywords（非空数组）、category、tags（非空字符串数组）；WorkBuddy 条目另必须有 strict；
         source 必须是字符串；
     (c) 条目集合准确：ZCode 市场 = plugins/ 下全部带 `.zcode-plugin/plugin.json` 的子目录，
         WorkBuddy 市场 = plugins/ 下全部带 `.codebuddy-plugin/plugin.json` 的子目录，
         多一个少一个都报错；条目 name 不得重复；
     (d) 条目与同宿主插件清单一致：name = 目录名 = 插件清单 name，version = 插件清单 version，
         source 恰为 `./<插件仓库相对路径>` 且目录真实存在，license、keywords = 插件清单同名字段，
         author = 插件清单 author；
     (e) 两份市场清单一致：name 相同；两份都登记的插件，条目的 name、source、displayName、
         displayName_i18n、description、description_i18n、version、author、homepage、repository、
         category、tags 逐项相等；
     (f) 范围外清单不得存在：仓库根不得有 `.claude-plugin/` 目录；插件目录下不得有
         `.claude-plugin/`、`.codex-plugin/` 目录。
"""

import json
import sys
from pathlib import Path

try:
    # 直接执行本脚本（python tools/validate_manifests.py）时 tools/ 在 sys.path[0]
    from plugin_layout import VERSION_PATTERN, discover_plugins, discover_skills, read_skill_version, resolve_packages_source_root
except ImportError:
    # 以 tools.validate_manifests 模块方式被导入时（如 tests/run_infra_tests.py 同款注入路径）
    from tools.plugin_layout import VERSION_PATTERN, discover_plugins, discover_skills, read_skill_version, resolve_packages_source_root

# MARKETPLACE_REL：ZCode 市场清单相对路径（仓库根，ZCode 按序探测的原生读取位置）
MARKETPLACE_REL = Path("marketplace.json")
# WORKBUDDY_MARKETPLACE_REL：WorkBuddy 市场清单相对路径（CodeBuddy 插件体系固定读取位置）
WORKBUDDY_MARKETPLACE_REL = Path(".codebuddy-plugin/marketplace.json")
# ZCODE_MANIFEST_REL / CODEBUDDY_MANIFEST_REL：插件清单相对路径
ZCODE_MANIFEST_REL = Path(".zcode-plugin/plugin.json")
CODEBUDDY_MANIFEST_REL = Path(".codebuddy-plugin/plugin.json")

# MARKET_TOP_REQUIRED / WORKBUDDY_TOP_REQUIRED：两份市场清单的顶层必需字段
# （WorkBuddy 官方形态不写顶层 version，故无此项）
MARKET_TOP_REQUIRED = ("name", "version", "description", "description_i18n", "owner", "plugins")
WORKBUDDY_TOP_REQUIRED = ("name", "description", "owner", "plugins")
# ZCODE_OWNER_SUB_REQUIRED / OWNER_SUB_REQUIRED：owner 对象必需子键（ZCode 清单另有 url）
ZCODE_OWNER_SUB_REQUIRED = ("name", "email", "url")
OWNER_SUB_REQUIRED = ("name", "email")
# I18N_SUB_REQUIRED：description_i18n 对象必需子键（ZCode 市场清单要求，WorkBuddy 清单无此字段）
I18N_SUB_REQUIRED = ("en", "zh-CN")
# AUTHOR_SUB_REQUIRED：市场条目 author 对象必需子键
AUTHOR_SUB_REQUIRED = ("name", "email")
# MARKET_ENTRY_REQUIRED_FIELDS：两份市场条目共有的必需字段
MARKET_ENTRY_REQUIRED_FIELDS = (
    "name", "source", "displayName", "displayName_i18n", "description", "description_i18n",
    "version", "author", "homepage", "repository", "license", "keywords", "category", "tags",
)
# WORKBUDDY_ENTRY_EXTRA_FIELDS：WorkBuddy 市场条目在共有必需字段之外另必须有的字段
WORKBUDDY_ENTRY_EXTRA_FIELDS = ("strict",)
# CROSS_MARKET_SHARED_FIELDS：(e) 断言两份市场都登记的条目必须逐项相等的字段
# （license、keywords 两宿主各取各的插件清单，不在此列）
CROSS_MARKET_SHARED_FIELDS = (
    "name", "source", "displayName", "displayName_i18n", "description", "description_i18n",
    "version", "author", "homepage", "repository", "category", "tags",
)
# FORBIDDEN_PLUGIN_MARKET_DIRS：插件目录下不得存在的范围外清单目录名
FORBIDDEN_PLUGIN_MARKET_DIRS = (".claude-plugin", ".codex-plugin")
# ROOT_FORBIDDEN_MARKET_DIR：仓库根不得存在的范围外清单目录名（ZCode 已改读仓库根 marketplace.json）
ROOT_FORBIDDEN_MARKET_DIR = ".claude-plugin"


# ===========一、清单读取==========
def _load_json(path: Path) -> dict:
    """读取 JSON 清单文件。

    Args:
        path: 清单文件路径。
    Returns:
        解析后的字典。
    Raises:
        RuntimeError: 文件不存在或 JSON 解析失败（中文报错指名路径）。
    """
    if not path.is_file():
        raise RuntimeError(f"清单文件缺失: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"清单 JSON 解析失败: {path}: {exc}") from exc


# ===========二、逐插件校验==========
def validate_plugin(repo_root: Path, plugin: str, market_index: dict[str, dict]) -> list[str]:
    """校验单个插件的清单一致性，返回该插件的全部问题（中文描述）。

    Args:
        repo_root: 仓库根目录。
        plugin: 插件目录名。
        market_index: 市场条目索引（name -> 条目）。
    Returns:
        问题列表；为空表示该插件全部通过。
    """
    errors: list[str] = []
    plugin_dir = repo_root / plugin
    # plugin_name：插件目录名（plugin 为仓库相对路径，清单 name 只与目录名本身比较）
    plugin_name = Path(plugin).name
    zcode = _load_json(plugin_dir / ZCODE_MANIFEST_REL)
    #   1. name 必须等于目录名
    if zcode.get("name") != plugin_name:
        errors.append(f"[{plugin}] .zcode-plugin/plugin.json 的 name={zcode.get('name')!r} 不等于目录名 {plugin_name!r}")
    #   2. version 必须匹配 x.y.z
    version = zcode.get("version")
    if not isinstance(version, str) or not VERSION_PATTERN.match(version):
        errors.append(f"[{plugin}] .zcode-plugin/plugin.json 的 version={version!r} 不匹配 x.y.z 形态")
    #   3. WorkBuddy 专家卡清单（可选）：name、version 必须与 .zcode-plugin 清单一致
    codebuddy_path = plugin_dir / CODEBUDDY_MANIFEST_REL
    if codebuddy_path.is_file():
        codebuddy = _load_json(codebuddy_path)
        if codebuddy.get("name") != zcode.get("name"):
            errors.append(
                f"[{plugin}] .codebuddy-plugin/plugin.json 的 name={codebuddy.get('name')!r} 与 .zcode-plugin 清单 name={zcode.get('name')!r} 不一致"
            )
        if codebuddy.get("version") != zcode.get("version"):
            errors.append(
                f"[{plugin}] .codebuddy-plugin/plugin.json 的 version={codebuddy.get('version')!r} 与 .zcode-plugin 清单 version={zcode.get('version')!r} 不一致"
            )
    #   4. 市场条目：恰有一条同名，source 等于 ./<插件仓库相对路径>，version 一致
    market_entries = [e for e in market_index.values() if e.get("name") == plugin_name]
    if len(market_entries) != 1:
        errors.append(f"[{plugin}] 市场 {MARKETPLACE_REL.as_posix()} 中同名条目数={len(market_entries)}，应为 1")
    else:
        entry = market_entries[0]
        if entry.get("source") != f"./{plugin}":
            errors.append(f"[{plugin}] 市场条目 source={entry.get('source')!r} 不等于 './{plugin}'")
        if entry.get("version") != zcode.get("version"):
            errors.append(
                f"[{plugin}] 市场条目 version={entry.get('version')!r} 与 .zcode-plugin 清单 version={zcode.get('version')!r} 不一致"
            )
    return errors


# ===========三、市场清单校验（两份清单逐条断言）==========
def _check_top_level(label: str, market: dict, top_required: tuple[str, ...], owner_required: tuple[str, ...], require_i18n: bool) -> list[str]:
    """(a) 断言：市场清单顶层必需字段齐全，owner 与 description_i18n 子键齐全，plugins 非空数组。

    Args:
        label: 市场清单标识（报错文案用，如 "ZCode 市场 marketplace.json"）。
        market: 已解析的市场清单字典。
        top_required: 顶层必需字段名元组。
        owner_required: owner 对象必需子键元组。
        require_i18n: 是否要求顶层 description_i18n（ZCode 清单要求，WorkBuddy 清单无此字段）。
    Returns:
        问题列表；为空表示该清单顶层字段全部齐全。
    """
    errors: list[str] = []
    #   1. 顶层必需字段逐个检查
    for field in top_required:
        if field not in market:
            errors.append(f"[{label}] 顶层缺字段 {field!r}")
    #   2. owner 子键检查（owner 存在但不是对象时如实报错）
    owner = market.get("owner")
    if isinstance(owner, dict):
        for sub in owner_required:
            if sub not in owner:
                errors.append(f"[{label}] owner 缺子键 {sub!r}")
    elif "owner" in market:
        errors.append(f"[{label}] owner 须为对象，现为 {type(owner).__name__}")
    #   3. description_i18n 子键检查（仅 ZCode 市场清单要求）
    if require_i18n:
        i18n = market.get("description_i18n")
        if isinstance(i18n, dict):
            for sub in I18N_SUB_REQUIRED:
                if sub not in i18n:
                    errors.append(f"[{label}] description_i18n 缺子键 {sub!r}")
        elif "description_i18n" in market:
            errors.append(f"[{label}] description_i18n 须为对象，现为 {type(i18n).__name__}")
    #   4. plugins 必须是非空数组
    entries = market.get("plugins")
    if not isinstance(entries, list) or not entries:
        errors.append(f"[{label}] plugins 须为非空数组，现为 {type(entries).__name__}（长度 {len(entries) if isinstance(entries, list) else '非数组'}）")
    return errors


def _check_entry_fields(label: str, entry: dict, extra_fields: tuple[str, ...]) -> list[str]:
    """(b) 断言：单个市场条目的必需字段齐全且形态合规。

    Args:
        label: 条目标识（报错文案用，含市场名与条目 name）。
        entry: 市场条目字典。
        extra_fields: 该市场条目在共有必需字段之外另必须有的字段（WorkBuddy 市场为 strict）。
    Returns:
        问题列表；为空表示该条目字段全部齐全合规。
    """
    errors: list[str] = []
    #   1. 共有必需字段 + 宿主附加字段逐个检查
    for field in MARKET_ENTRY_REQUIRED_FIELDS + extra_fields:
        if field not in entry:
            errors.append(f"[{label}] 缺字段 {field!r}")
    #   2. source 必须是字符串
    if "source" in entry and not isinstance(entry["source"], str):
        errors.append(f"[{label}] source 须为字符串，现为 {type(entry['source']).__name__}")
    #   3. author 子键检查
    author = entry.get("author")
    if isinstance(author, dict):
        for sub in AUTHOR_SUB_REQUIRED:
            if sub not in author:
                errors.append(f"[{label}] author 缺子键 {sub!r}")
    elif "author" in entry:
        errors.append(f"[{label}] author 须为对象，现为 {type(author).__name__}")
    #   4. keywords、tags 必须是非空字符串数组
    for field in ("keywords", "tags"):
        value = entry.get(field)
        is_str_array = isinstance(value, list) and bool(value) and all(isinstance(item, str) for item in value)
        if field in entry and not is_str_array:
            errors.append(f"[{label}] {field} 须为非空字符串数组")
    #   5. strict 必须显式为 true（CodeBuddy 默认即 true；写成 false 等于放行无清单插件）
    if "strict" in entry and entry["strict"] is not True:
        errors.append(f"[{label}] strict 须为 true，实际 {entry['strict']!r}")
    return errors


def _check_entry_matches_manifest(label: str, entry: dict, repo_root: Path, plugin_rel: str, manifest_rel: Path) -> list[str]:
    """(d) 断言：单个市场条目与同宿主插件清单一致。

    Args:
        label: 条目标识（报错文案用）。
        entry: 市场条目字典。
        repo_root: 仓库根目录。
        plugin_rel: 插件目录的仓库相对路径（如 plugins/<目录名>）。
        manifest_rel: 该宿主插件清单的仓库内相对路径（.zcode-plugin 或 .codebuddy-plugin）。
    Returns:
        问题列表；为空表示该条目与插件清单完全一致。
    """
    errors: list[str] = []
    # plugin_name：插件目录名；manifest：同宿主插件清单
    plugin_name = Path(plugin_rel).name
    manifest = _load_json(repo_root / plugin_rel / manifest_rel)
    #   1. name = 目录名 = 插件清单 name
    if entry.get("name") != plugin_name:
        errors.append(f"[{label}] name={entry.get('name')!r} 不等于目录名 {plugin_name!r}")
    if entry.get("name") != manifest.get("name"):
        errors.append(f"[{label}] name={entry.get('name')!r} 与插件清单 name={manifest.get('name')!r} 不一致")
    #   2. version = 插件清单 version
    if entry.get("version") != manifest.get("version"):
        errors.append(f"[{label}] version={entry.get('version')!r} 与插件清单 version={manifest.get('version')!r} 不一致")
    #   3. source 恰为 ./<插件仓库相对路径>，且目标目录真实存在
    source = entry.get("source")
    expected_source = f"./{plugin_rel}"
    if source != expected_source:
        errors.append(f"[{label}] source={source!r} 不等于 {expected_source!r}")
    elif isinstance(source, str):
        # target_dir：source 去掉 ./ 前缀后的仓库相对目录
        target_dir = source[2:] if source.startswith("./") else source
        if not (repo_root / target_dir).is_dir():
            errors.append(f"[{label}] source 指向的目录不存在: {target_dir}")
    #   4. license、keywords = 插件清单同名字段（宿主各自的清单各自为准）
    for field in ("license", "keywords"):
        if entry.get(field) != manifest.get(field):
            errors.append(f"[{label}] {field}={entry.get(field)!r} 与插件清单 {field}={manifest.get(field)!r} 不一致")
    #   5. author = 插件清单 author
    if entry.get("author") != manifest.get("author"):
        errors.append(f"[{label}] author={entry.get('author')!r} 与插件清单 author={manifest.get('author')!r} 不一致")
    return errors


def validate_marketplaces(repo_root: Path, plugins: list[str]) -> list[str]:
    """校验两份市场清单（ZCode 根清单与 WorkBuddy 清单）的全部结构断言。

    覆盖 (a) 顶层字段齐全、(b) 条目字段齐全、(c) 条目集合准确、(d) 条目与同宿主
    插件清单一致、(e) 两份市场清单一致、(f) 范围外清单不得存在。

    Args:
        repo_root: 仓库根目录。
        plugins: 全部插件的仓库相对路径列表（tools/plugin_layout.py 同源发现）。
    Returns:
        问题列表（中文描述，指名文件与条目）；为空表示两份市场清单全部合规。
    Raises:
        RuntimeError: 任一市场清单文件缺失或 JSON 解析失败（中文报错指名路径，由调用方阻断）。
    """
    errors: list[str] = []
    # zcode_path / workbuddy_path：两份市场清单路径
    zcode_path = repo_root / MARKETPLACE_REL
    workbuddy_path = repo_root / WORKBUDDY_MARKETPLACE_REL
    zcode_market = _load_json(zcode_path)
    workbuddy_market = _load_json(workbuddy_path)
    # zcode_label / workbuddy_label：报错文案里的清单标识
    zcode_label = f"ZCode 市场 {MARKETPLACE_REL.as_posix()}"
    workbuddy_label = f"WorkBuddy 市场 {WORKBUDDY_MARKETPLACE_REL.as_posix()}"
    #   (a) 顶层字段齐全
    errors.extend(_check_top_level(zcode_label, zcode_market, MARKET_TOP_REQUIRED, ZCODE_OWNER_SUB_REQUIRED, require_i18n=True))
    errors.extend(_check_top_level(workbuddy_label, workbuddy_market, WORKBUDDY_TOP_REQUIRED, OWNER_SUB_REQUIRED, require_i18n=False))
    #   (b) 条目字段齐全（ZCode 全部条目；WorkBuddy 全部条目另要求 strict）
    for index, entry in enumerate(zcode_market.get("plugins", [])):
        entry_label = f"{zcode_label} 条目[{index}] name={entry.get('name')!r}"
        errors.extend(_check_entry_fields(entry_label, entry, extra_fields=()))
    for index, entry in enumerate(workbuddy_market.get("plugins", [])):
        entry_label = f"{workbuddy_label} 条目[{index}] name={entry.get('name')!r}"
        errors.extend(_check_entry_fields(entry_label, entry, extra_fields=WORKBUDDY_ENTRY_EXTRA_FIELDS))
    #   (c) 条目集合准确：期望集合来自 plugin_layout 的插件发现（同源口径）
    # zcode_expected / workbuddy_expected：两份市场各自应登记的插件目录名集合
    zcode_expected = {Path(p).name for p in plugins}
    workbuddy_expected = {
        Path(p).name for p in plugins if (repo_root / p / CODEBUDDY_MANIFEST_REL).is_file()
    }
    # zcode_names / workbuddy_names：两份市场的条目 name 列表（重复即报错）
    zcode_names = [entry.get("name") for entry in zcode_market.get("plugins", [])]
    workbuddy_names = [entry.get("name") for entry in workbuddy_market.get("plugins", [])]
    for label, names, expected in (
        (zcode_label, zcode_names, zcode_expected),
        (workbuddy_label, workbuddy_names, workbuddy_expected),
    ):
        duplicates = sorted({name for name in names if names.count(name) > 1})
        if duplicates:
            errors.append(f"[{label}] 条目 name 重复: {duplicates}")
        name_set = set(names)
        missing = sorted(expected - name_set)
        extra = sorted(name_set - expected)
        if missing:
            errors.append(f"[{label}] 缺少应登记的插件条目: {missing}")
        if extra:
            errors.append(f"[{label}] 登记了不存在的插件条目: {extra}")
    #   (d) 条目与同宿主插件清单一致：逐插件找同名条目校验
    # name_to_rel：插件目录名 -> 插件仓库相对路径（两份市场条目反查插件用）
    name_to_rel = {Path(p).name: p for p in plugins}
    for entry in zcode_market.get("plugins", []):
        plugin_rel = name_to_rel.get(entry.get("name"))
        if plugin_rel is not None:
            entry_label = f"{zcode_label} 条目 name={entry.get('name')!r}"
            errors.extend(_check_entry_matches_manifest(entry_label, entry, repo_root, plugin_rel, ZCODE_MANIFEST_REL))
    for entry in workbuddy_market.get("plugins", []):
        plugin_rel = name_to_rel.get(entry.get("name"))
        if plugin_rel is not None and (repo_root / plugin_rel / CODEBUDDY_MANIFEST_REL).is_file():
            entry_label = f"{workbuddy_label} 条目 name={entry.get('name')!r}"
            errors.extend(_check_entry_matches_manifest(entry_label, entry, repo_root, plugin_rel, CODEBUDDY_MANIFEST_REL))
    #   (e) 两份市场清单一致：顶层 name 相同；双登记条目共有字段逐项相等
    if zcode_market.get("name") != workbuddy_market.get("name"):
        errors.append(
            f"[两市场] 顶层 name 不一致: {zcode_label} name={zcode_market.get('name')!r}，{workbuddy_label} name={workbuddy_market.get('name')!r}"
        )
    # workbuddy_by_name：WorkBuddy 市场条目索引（name -> 条目；重复由 (c) 报错，此处取首个比对）
    workbuddy_by_name: dict[str, dict] = {}
    for entry in workbuddy_market.get("plugins", []):
        workbuddy_by_name.setdefault(entry.get("name"), entry)
    for entry in zcode_market.get("plugins", []):
        counterpart = workbuddy_by_name.get(entry.get("name"))
        if counterpart is None:
            continue
        for field in CROSS_MARKET_SHARED_FIELDS:
            if entry.get(field) != counterpart.get(field):
                errors.append(
                    f"[两市场] 插件 {entry.get('name')!r} 的条目字段 {field!r} 两份清单不一致: "
                    f"{zcode_label}={entry.get(field)!r}，{workbuddy_label}={counterpart.get(field)!r}"
                )
    #   (f) 范围外清单不得存在：仓库根无 .claude-plugin/，插件目录无 .claude-plugin/、.codex-plugin/
    if (repo_root / ROOT_FORBIDDEN_MARKET_DIR).is_dir():
        errors.append(f"[范围外清单] 仓库根不得存在 {ROOT_FORBIDDEN_MARKET_DIR}/ 目录（市场清单已落位仓库根 {MARKETPLACE_REL.as_posix()}）")
    # plugins_root：插件位置事实源目录（release-publish.json 的 install.packages_source.dir）
    plugins_root = resolve_packages_source_root(repo_root)
    for child in plugins_root.iterdir():
        if not child.is_dir() or child.name.startswith("."):
            continue
        for forbidden in FORBIDDEN_PLUGIN_MARKET_DIRS:
            if (child / forbidden).is_dir():
                errors.append(f"[范围外清单] 插件目录 {child.name}/ 下不得存在 {forbidden}/ 目录")
    return errors


# ===========四、主本技能版本校验==========
def validate_skill_versions(repo_root: Path) -> list[str]:
    """校验全部主本技能的 SKILL.md 必须带合法 metadata.version（副本不查）。

    Args:
        repo_root: 仓库根目录。
    Returns:
        问题列表（中文描述，指名技能）；为空表示全部通过。
    """
    errors: list[str] = []
    for entry in discover_skills(repo_root):
        version = read_skill_version(entry.path / "SKILL.md")  # 该技能的 metadata.version
        if version is None:
            errors.append(f"[{entry.plugin}/skills/{entry.name}] SKILL.md 缺 metadata.version（技能版本号，回流基线定位依赖它）")
        elif not VERSION_PATTERN.match(version):
            errors.append(f"[{entry.plugin}/skills/{entry.name}] SKILL.md 的 metadata.version={version!r} 不匹配 x.y.z 形态")
    return errors


# ===========五、模块入口==========
def main() -> int:
    """校验入口：发现插件、加载市场清单、逐插件与逐主本技能校验并断言两份市场清单结构，中文打印结果并给出退出码。

    Returns:
        全部通过返回 0；任一不符返回 1。
    """
    try:
        # repo_root：仓库根（脚本位于 tools/ 下，取上一级）
        repo_root = Path(__file__).resolve().parent.parent
        plugins = discover_plugins(repo_root)
        market = _load_json(repo_root / MARKETPLACE_REL)
        # market_index：name -> 市场条目（重复 name 由 validate_marketplaces 的 (c) 断言报错）
        market_index: dict[str, dict] = {}
        for entry in market.get("plugins", []):
            market_index[entry.get("name")] = entry
        #   1. 逐插件校验 + 主本技能版本校验 + 两份市场清单结构断言
        all_errors: list[str] = []
        for plugin in plugins:
            all_errors.extend(validate_plugin(repo_root, plugin, market_index))
        all_errors.extend(validate_skill_versions(repo_root))
        all_errors.extend(validate_marketplaces(repo_root, plugins))
        #   2. 市场条目不得指向不存在的插件目录（目录须含 .zcode-plugin/plugin.json）
        plugin_set = set(plugins)
        for name, entry in market_index.items():
            source = entry.get("source", "")
            target = source[2:] if isinstance(source, str) and source.startswith("./") else source
            if target not in plugin_set:
                all_errors.append(f"[市场] 条目 name={name!r} source={source!r} 找不到对应插件目录")
    except RuntimeError as exc:
        # 清单缺失 / JSON 解析失败：中文报错后阻断
        print(f"[ERROR] {exc}")
        return 1
    #   3. 结果输出：无错列出插件清单，有错逐条中文报错
    if all_errors:
        print(f"====清单校验失败====: {len(all_errors)} 处不符（插件 {len(plugins)} 个）:")
        for err in all_errors:
            print(f"  {err}")
        return 1
    print(f"====清单校验通过====: {len(plugins)} 个插件清单与两份市场清单全部一致，主本技能版本全部合规")
    for plugin in plugins:
        version = _load_json(repo_root / plugin / ZCODE_MANIFEST_REL)["version"]
        print(f"  {plugin} @ {version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
