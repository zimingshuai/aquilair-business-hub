"""把单个技能目录打包为可上传平台的分发 zip。

主要 Input：一个或多个技能名（命令行参数，对应各插件 skills/<技能名>/ 目录，
tools/plugin_layout.py 同源定位，同步副本排除）；可选 --out 分发输出目录。
主要 Output：缺省模式——<技能所在 skills 目录>/<技能名>.zip（仓库内测试口径）；
分发模式（--out）——<out>/<技能名>-<版本号>.zip（版本号取 SKILL.md 的
metadata.version，缺失即报错不降级）。两种模式 SKILL.md 均位于压缩包根目录
（上传界面硬性要求），包含 references/、scripts/、evals/ 与 .meta-cache/ 元数据
快照（fetch_meta.py 依赖，可重建）；仓库根含知识库源文档区 aquilair-knowledge/sources/
时一并收录（zip 内保持同名坐标，references 的出处标注在分发包内可解析溯源链；
本仓不设知识库，向上定位返回 None 即不收录），排除 __pycache__ 编译缓存；条目路径统一正斜杠，
避免 Windows 反斜杠导致平台解析失败。
"""

import argparse
import sys
import zipfile
from pathlib import Path

try:
    # 直接执行本脚本（python tools/pack_skill.py）时 tools/ 在 sys.path[0]
    from plugin_layout import discover_skills, read_skill_version
except ImportError:
    # 以 tools.pack_skill 模块方式被导入时（tests/run_infra_tests.py 注入仓库根路径）
    from tools.plugin_layout import discover_skills, read_skill_version

# PACK_ITEMS：打包清单——SKILL.md 必备（缺失即报错），其余为可选目录，存在才打包
PACK_ITEMS = ("SKILL.md", "references", "scripts", "evals", ".meta-cache")
# EXCLUDED_DIRS：排除目录——Python 编译缓存不进分发包
EXCLUDED_DIRS = {"__pycache__"}
# KNOWLEDGE_SOURCE_DIR：知识库源文档区（仓库根相对路径）——随每个技能 zip 分发，
# zip 内保持 aquilair-knowledge/sources/ 坐标不变，references 出处标注得以在包内溯源
KNOWLEDGE_SOURCE_DIR = Path("aquilair-knowledge/sources")


# ===========一、打包核心==========
def locate_repo_root(skills_dir: Path) -> Path | None:
    """从技能所在 skills 目录向上定位仓库根（含知识库源文档区的祖先）。

    Args:
        skills_dir: 技能所在的 skills 目录路径（<插件>/skills）。
    Returns:
        仓库根路径；向上 5 层内未找到 aquilair-knowledge 时返回 None
        （打包器被用于临时目录副本等无仓库场景时，知识库自然缺席）。
    """
    # current：逐级上移的候选祖先目录
    current = skills_dir
    for _ in range(5):
        if (current / KNOWLEDGE_SOURCE_DIR).is_dir():
            return current
        current = current.parent
    return None


def pack_skill(skill_name: str, skills_dir: Path, out_dir: Path | None = None) -> Path:
    """打包单个技能目录为根目录含 SKILL.md 的分发 zip。

    Args:
        skill_name: 技能名，即 skills/ 下的目录名，也用作 zip 文件名前段。
        skills_dir: 技能所在的 skills 目录路径（<插件>/skills）。
        out_dir: 分发输出目录（可选）——给出时 zip 写入
            <out_dir>/<技能名>-<版本号>.zip（版本号取 SKILL.md 的 metadata.version）；
            None 时写入 <skills_dir>/<技能名>.zip（仓库内既有口径）。
    Returns:
        生成的 zip 文件路径。
    Raises:
        FileNotFoundError: 技能目录不存在或缺少 SKILL.md。
        ValueError: 分发模式下 SKILL.md 缺 metadata.version（zip 名必须含版本号，
            版本缺失即失败，不降级）。
    """
    # skill_dir：待打包的技能源目录
    skill_dir = skills_dir / skill_name
    if not (skill_dir / "SKILL.md").is_file():
        raise FileNotFoundError(f"技能目录缺失 SKILL.md: {skill_dir}")
    if out_dir is None:
        # 缺省模式：zip 落技能所在 skills 目录（与既有调用方口径一致）
        zip_path = skills_dir / f"{skill_name}.zip"
    else:
        #   1. 分发模式：版本号是 zip 文件名的一部分，缺失即报错
        version = read_skill_version(skill_dir / "SKILL.md")  # SKILL.md 的 metadata.version
        if version is None:
            raise ValueError(f"SKILL.md 缺 metadata.version，无法生成带版本号的分发 zip: {skill_dir}")
        out_dir.mkdir(parents=True, exist_ok=True)
        #   2. zip 落分发目录，覆盖旧包
        zip_path = out_dir / f"{skill_name}-{version}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for item in PACK_ITEMS:
            # item_path：清单项的绝对路径，文件直接写入，目录递归遍历
            item_path = skill_dir / item
            if item_path.is_file():
                zf.write(item_path, item)
            elif item_path.is_dir():
                for full in sorted(item_path.rglob("*")):
                    if any(part in EXCLUDED_DIRS for part in full.parts):
                        continue
                    if full.is_file():
                        zf.write(full, full.relative_to(skill_dir).as_posix())
        # repo_root：仓库根（含知识库源文档区的祖先）；临时副本场景为 None，跳过收录
        repo_root = locate_repo_root(skills_dir)
        if repo_root is not None:
            for full in sorted((repo_root / KNOWLEDGE_SOURCE_DIR).rglob("*")):
                if any(part in EXCLUDED_DIRS for part in full.parts):
                    continue
                if full.is_file():
                    # zip 内保持仓库相对坐标（aquilair-knowledge/sources/...），标注可解析
                    zf.write(full, full.relative_to(repo_root).as_posix())
    return zip_path


# ===========二、命令行入口==========
def main(argv: list[str] | None = None) -> int:
    """解析技能名参数并逐个打包，打印每个 zip 的绝对路径。

    Args:
        argv: 命令行参数列表，缺省取 sys.argv[1:]。
    Returns:
        进程退出码：全部成功 0，任一失败 1。
    """
    parser = argparse.ArgumentParser(description="打包技能为可上传的分发 zip")
    parser.add_argument("skills", nargs="+", help="技能名列表，对应各插件 skills/<技能名>/ 目录")
    parser.add_argument("--out", type=Path, default=None,
                        help="分发输出目录（zip 名含 SKILL.md 的 metadata.version）；"
                             "缺省写入技能所在 skills 目录（zip 名不含版本号）")
    args = parser.parse_args(argv)
    # repo_root：仓库根（脚本位于 tools/ 下，取上一级）
    repo_root = Path(__file__).resolve().parent.parent
    # skill_entries：主本技能条目全量（plugin_layout 同源发现，同步副本排除——副本不参与定位）
    skill_entries = discover_skills(repo_root)
    failed = False
    for skill_name in args.skills:
        # hits：同名主本技能命中（主本唯一，多处命中即布局异常）
        hits = [entry for entry in skill_entries if entry.name == skill_name]
        if not hits:
            available = sorted(entry.name for entry in skill_entries)
            print(f"====打包失败====: 未找到技能 {skill_name}，可用技能: {available}")
            failed = True
            continue
        if len(hits) > 1:
            locations = "、".join(str(entry.path) for entry in hits)
            print(f"====打包失败====: 技能 {skill_name} 命中多处主本: {locations}（主本应唯一）")
            failed = True
            continue
        entry = hits[0]
        try:
            zip_path = pack_skill(skill_name, entry.skills_dir, args.out)
        except (FileNotFoundError, ValueError) as exc:
            print(f"====打包失败====: {exc}")
            failed = True
            continue
        print(f"====打包成功====: {zip_path}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
