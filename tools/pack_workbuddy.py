"""WorkBuddy 专家包安装包构建：事实源目录下各专家包目录原样拷入 zip（拷目录打 zip）。

用途：发版同步飞书的 command 工件调用本脚本（在标签快照内运行）。包 = 插件位置唯一
事实源目录（release-publish.json 的 install.packages_source.dir，仓库相对）下含
.codebuddy-plugin/plugin.json 的子目录（隐藏目录与同键 non_package_dirs 登记目录除外，
两者均从配置文件读取不写死）；目录内容即运行时 plugins\\cache\\<市场>\\<插件>\\<版本>\\
里的样子，清单原样在 <包>/.codebuddy-plugin/plugin.json，不再移位、不再注入任何东西
（技能 / .mcp.json / 知识快照已在包目录内）。不做任何本机 WorkBuddy 登记，不引用本机目录。

主要 Input：--out 输出目录（必填；zip 写入其中）；仓库根布局与 release-publish.json。
主要 Output：<out>/<包名>-<版本>.zip × N（deflate、正斜杠、无目录条目），
确定性打包：同一目录连续两次打包 sha256 相同——条目按 zip 内路径排序、时间戳固定
(1980,1,1,0,0,0)、外部属性统一 0o644<<16、create_system 固定 0，剔除 __pycache__/
.pyc/.git/.meta-cache 与既有 zip 产物（zip 是打包产物不是源内容，防 zip 套 zip）；
任一清单缺失/字段不全/name 与目录名不一致，或存在既无清单也未在 non_package_dirs
登记的子目录，即非零退出（中文报错，不降级）。
"""

import argparse
import json
import sys
import zipfile
from pathlib import Path

try:
    # 直接执行本脚本（python tools/pack_workbuddy.py）时 tools/ 在 sys.path[0]
    from plugin_layout import read_packages_source, resolve_packages_source_root
except ImportError:
    # 以 tools.pack_workbuddy 模块方式被导入时（tests 等注入仓库根路径）
    from tools.plugin_layout import read_packages_source, resolve_packages_source_root

# REPO_ROOT：仓库根目录（本脚本位于 tools/，其上一级即根；标签快照内同样成立）
REPO_ROOT = Path(__file__).resolve().parents[1]
# CODEBUDDY_MANIFEST_REL：专家包判定标记——子目录含此清单即 WorkBuddy 专家包
CODEBUDDY_MANIFEST_REL = Path(".codebuddy-plugin") / "plugin.json"
# SKIP_DIRS / SKIP_SUFFIXES：不入包的目录与后缀（Python 编译缓存、git 元数据、
# 运行时元数据缓存与既有 zip 产物）
SKIP_DIRS = {"__pycache__", ".git", ".meta-cache"}
SKIP_SUFFIXES = (".pyc", ".zip")
# FIXED_DATE_TIME：确定性打包的固定时间戳（1980-01-01 00:00:00，zip 格式最早可用时刻）
FIXED_DATE_TIME = (1980, 1, 1, 0, 0, 0)
# FIXED_EXTERNAL_ATTR：确定性打包的统一外部属性（0o644 rw-r--r-- 左移 16 位）
FIXED_EXTERNAL_ATTR = 0o644 << 16


# ===========一、包发现与配置加载==========
def discover_packages(source_root: Path, non_package_dirs: list[str], source_dir_label: str) -> list[Path]:
    """发现事实源目录下的专家包目录（含 .codebuddy-plugin/plugin.json 的子目录）。

    Args:
        source_root: 事实源目录绝对路径（release-publish.json 的
            install.packages_source.dir 所指，"." 即仓库根）。
        non_package_dirs: 配置登记的不打包目录名列表。
        source_dir_label: 事实源 dir 原始取值（报错文案指名用）。
    Returns:
        专家包目录路径列表（按目录名排序）；隐藏目录与登记目录跳过。
    Raises:
        SystemExit: 存在既没有专家包清单、也没有在 non_package_dirs 登记的子目录时终止
            （与发布链目录发现同一纪律：不静默跳过，漏登记会让两处对包集合的判断不一致）。
    """
    # excluded：登记目录名集合（成员测试用）
    excluded = set(non_package_dirs)
    packages = []
    for entry in sorted(source_root.iterdir()):
        # 隐藏目录/文件与登记目录跳过；专家包判定标记 = 子目录下的 .codebuddy-plugin/plugin.json
        if not entry.is_dir() or entry.name.startswith(".") or entry.name in excluded:
            continue
        if (entry / CODEBUDDY_MANIFEST_REL).is_file():
            packages.append(entry)
        else:
            raise SystemExit(
                f"[错误] 事实源目录（install.packages_source.dir={source_dir_label!r}）下的目录"
                f"既没有专家包清单（{CODEBUDDY_MANIFEST_REL.as_posix()}），"
                f"也没有在 release-publish.json 的 install.packages_source.non_package_dirs 里登记: {entry}")
    return packages


# ===========二、确定性打包核心==========
def collect_files(package_dir: Path) -> list[Path]:
    """收集包目录下全部待入包文件（跳过排除目录与后缀），按相对路径排序保证可复现。

    Args:
        package_dir: 专家包源目录（仓库根下）。
    Returns:
        源文件绝对路径列表（按仓库相对路径排序）。
    """
    files = []  # 待入包文件列表
    for path in sorted(package_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(package_dir)  # 相对包目录的路径（判断排除项用）
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if path.name.endswith(SKIP_SUFFIXES):
            continue
        files.append(path)
    return files


def pack_one(package_dir: Path, out_dir: Path) -> Path:
    """把单个专家包目录原样拷入 zip（清单原样在 .codebuddy-plugin/，不注入任何东西）。

    Args:
        package_dir: 专家包源目录。
        out_dir: zip 输出目录（不存在则创建）。
    Returns:
        生成的 zip 文件路径。
    Raises:
        SystemExit: 清单缺失、JSON 非法、name/version 字段不全或 name 与目录名不一致时终止。
    """
    #   1. 读清单：包名与版本是 zip 文件名来源，且 name 必须等于目录名
    manifest_path = package_dir / CODEBUDDY_MANIFEST_REL
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))  # 包清单（name/version）
    name = manifest.get("name")  # 包名（zip 根目录名与文件名前段）
    version = manifest.get("version")  # 包版本（zip 文件名后段）
    if not name or not version:
        raise SystemExit(f"[错误] 清单缺 name 或 version 字段: {manifest_path}")
    if name != package_dir.name:
        raise SystemExit(f"[错误] 清单 name={name!r} 与目录名 {package_dir.name!r} 不一致: {manifest_path}")
    #   2. 收集条目：(zip 内路径, 源文件路径)，zip 根目录 = <包名>/
    entries = [
        (f"{name}/{path.relative_to(package_dir).as_posix()}", path)
        for path in collect_files(package_dir)
    ]
    if not any(entry[0] == f"{name}/{CODEBUDDY_MANIFEST_REL.as_posix()}" for entry in entries):
        raise SystemExit(f"[错误] 包收集结果里没有清单（异常）: {package_dir}")
    #   3. 写 zip：条目按 zip 内路径排序、时间戳/外部属性/create_system 固定
    #（不用 zf.write——它会取文件真实 mtime，破坏确定性）
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / f"{name}-{version}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for entry_name, source in sorted(entries, key=lambda item: item[0]):
            # info：固定元数据的 ZipInfo 条目（确定性打包核心）
            info = zipfile.ZipInfo(entry_name, date_time=FIXED_DATE_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = FIXED_EXTERNAL_ATTR
            info.create_system = 0
            archive.writestr(info, source.read_bytes())
    return zip_path


# ===========三、模块入口===========
def main() -> int:
    """命令行入口：发现全部专家包并逐个打包，逐个打印结果。

    Returns:
        进程退出码：0=成功，2=参数错误，1=无包目录或打包失败。
    """
    parser = argparse.ArgumentParser(
        description="构建 WorkBuddy 专家包安装 zip（拷目录打 zip，<包名>-<版本>.zip × N）")
    parser.add_argument("--out", required=True, type=Path, help="zip 输出目录")
    args = parser.parse_args()
    try:
        # source_dir / non_package_dirs：插件位置唯一事实源（dir 与登记目录一次读取）
        source_dir, non_package_dirs = read_packages_source(REPO_ROOT)
        # packages_root：事实源目录绝对路径（dir 为 "." 即仓库根）
        packages_root = resolve_packages_source_root(REPO_ROOT)
    except RuntimeError as exc:
        # 事实源缺失/非法：中文报错后阻断（与原配置加载失败同款非零退出，不出堆栈）
        print(f"[错误] {exc}", file=sys.stderr)
        return 1
    package_dirs = discover_packages(packages_root, non_package_dirs, source_dir)
    if not package_dirs:
        print(f"[错误] 事实源目录下没有专家包目录（含 .codebuddy-plugin/plugin.json）: {packages_root}", file=sys.stderr)
        return 1
    for package_dir in package_dirs:
        zip_path = pack_one(package_dir, args.out)
        size_kb = zip_path.stat().st_size // 1024  # zip 大小（KB，打印用）
        print(f"====打包完成====: {zip_path.name}（{size_kb}KB）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
