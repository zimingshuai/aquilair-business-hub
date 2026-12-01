"""插件清单校验：插件位置事实源目录（release-publish.json 的 install.packages_source.dir）
下每个含 `.zcode-plugin/plugin.json` 的子目录视为插件，校验三处清单与技能版本的一致性。

主要 Input：仓库根目录布局（脚本位于 tools/ 下自动取上级为仓库根；插件位置走
tools/plugin_layout.py 的事实源读取），含各插件的 `.zcode-plugin/plugin.json`、
`.codebuddy-plugin/plugin.json`（可选）与根 `.claude-plugin/marketplace.json`，
以及各主本技能的 SKILL.md。
主要 Output：中文校验结果打印；全部通过退出码 0，任一不符退出码 1。

校验规则（与目标结构 1.5 / 1.7 节一致）：
  1. 清单 name 必须等于所在目录名；
  2. version 必须匹配 x.y.z 形态；
  3. 有 `.codebuddy-plugin/plugin.json` 时，两清单的 name、version 必须一致；
  4. 市场 `.claude-plugin/marketplace.json` 中恰有一条同名条目，其 source 等于
     `./<插件仓库相对路径>`（如 ./plugins/<目录名>）、version 一致；
  5. 市场里不得有找不到对应插件目录的条目；
  6. 每个主本技能的 SKILL.md 必须带 metadata.version 且匹配 x.y.z 形态
     （主本发现与版本读取复用 tools/plugin_layout.py，副本不查）。
"""

import json
import sys
from pathlib import Path

try:
    # 直接执行本脚本（python tools/validate_manifests.py）时 tools/ 在 sys.path[0]
    from plugin_layout import VERSION_PATTERN, discover_plugins, discover_skills, read_skill_version
except ImportError:
    # 以 tools.validate_manifests 模块方式被导入时（如 tests/run_infra_tests.py 同款注入路径）
    from tools.plugin_layout import VERSION_PATTERN, discover_plugins, discover_skills, read_skill_version

# MARKETPLACE_REL：市场清单相对路径；ZCODE_MANIFEST_REL / CODEBUDDY_MANIFEST_REL：插件清单相对路径
MARKETPLACE_REL = Path(".claude-plugin/marketplace.json")
ZCODE_MANIFEST_REL = Path(".zcode-plugin/plugin.json")
CODEBUDDY_MANIFEST_REL = Path(".codebuddy-plugin/plugin.json")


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
        errors.append(f"[{plugin}] 市场 .claude-plugin/marketplace.json 中同名条目数={len(market_entries)}，应为 1")
    else:
        entry = market_entries[0]
        if entry.get("source") != f"./{plugin}":
            errors.append(f"[{plugin}] 市场条目 source={entry.get('source')!r} 不等于 './{plugin}'")
        if entry.get("version") != zcode.get("version"):
            errors.append(
                f"[{plugin}] 市场条目 version={entry.get('version')!r} 与 .zcode-plugin 清单 version={zcode.get('version')!r} 不一致"
            )
    return errors


# ===========三、主本技能版本校验==========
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


# ===========四、模块入口==========
def main() -> int:
    """校验入口：发现插件、加载市场清单、逐插件与逐主本技能校验，中文打印结果并给出退出码。

    Returns:
        全部通过返回 0；任一不符返回 1。
    """
    try:
        # repo_root：仓库根（脚本位于 tools/ 下，取上一级）
        repo_root = Path(__file__).resolve().parent.parent
        plugins = discover_plugins(repo_root)
        market = _load_json(repo_root / MARKETPLACE_REL)
        # market_index：name -> 市场条目（重复 name 直接判定为市场侧问题）
        market_index: dict[str, dict] = {}
        for entry in market.get("plugins", []):
            name = entry.get("name")
            if name in market_index:
                print(f"[ERROR] 市场 .claude-plugin/marketplace.json 中存在重复条目 name={name!r}")
                return 1
            market_index[name] = entry
        #   1. 逐插件校验 + 主本技能版本校验
        all_errors: list[str] = []
        for plugin in plugins:
            all_errors.extend(validate_plugin(repo_root, plugin, market_index))
        all_errors.extend(validate_skill_versions(repo_root))
        #   2. 市场条目不得指向不存在的插件目录（目录须含 .zcode-plugin/plugin.json）
        plugin_set = set(plugins)
        for name, entry in market_index.items():
            source = entry.get("source", "")
            target = source[2:] if source.startswith("./") else source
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
    print(f"====清单校验通过====: {len(plugins)} 个插件三处清单一致，主本技能版本全部合规")
    for plugin in plugins:
        version = _load_json(repo_root / plugin / ZCODE_MANIFEST_REL)["version"]
        print(f"  {plugin} @ {version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
