"""hub 多包 WorkBuddy 安装包构建：对 workbuddy/experts-src/ 每个包打 <包名>-<版本>.zip。

用途：发版同步飞书的 command 工件调用本脚本（在标签快照内运行），按各包 plugin.json
装配四个独立专家包 zip——zip 根目录 = <包名>/，内容镜像 WorkBuddy 侧权威装配器
（~/.workbuddy/aquilair-tools/install_aquilair_team.py 的 build()）的文件装配：
包骨架（清单 / README / agents / avatars 等，清单落位 .codebuddy-plugin/plugin.json）
+ 清单 skills 数组声明的每个技能目录（取 plugins/business-hub/skills/<技能名>/）
+ .mcp.json（取 plugins/business-hub/.mcp.json，装配器同款口径）
+ aquilair-knowledge 整目录（仓根快照，SNAPSHOT.md 存在才随包）。
不做任何本机 WorkBuddy 登记，不引用本机目录。

主要 Input：--out 输出目录（必填；zip 写入其中）。
主要 Output：<out>/<包名>-<版本>.zip × N（deflate、正斜杠、无目录条目、条目排序稳定），
逐个打印；任一包清单/技能/MCP 配置缺失即非零退出（中文报错，不降级）。
"""

import argparse
import json
import sys
import zipfile
from pathlib import Path

# REPO_ROOT：仓库根目录（本脚本位于 tools/，其上一级即根；标签快照内同样成立）
REPO_ROOT = Path(__file__).resolve().parents[1]
# EXPERTS_SRC：四独立专家包的骨架源目录（一域一包）
EXPERTS_SRC = REPO_ROOT / "workbuddy" / "experts-src"
# HUB_PLUGIN：技能实体与 .mcp.json 所在插件目录（实测与装配器一致，不在仓根）
HUB_PLUGIN = REPO_ROOT / "plugins" / "business-hub"
# KNOWLEDGE：仓根知识快照目录（镜像装配器：SNAPSHOT.md 存在才随包）
KNOWLEDGE = REPO_ROOT / "aquilair-knowledge"
# SKIP_DIRS / SKIP_SUFFIXES：不入包的目录与后缀（镜像装配器 COPY_EXCLUDE 全集）
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".in_use", ".orphaned_at", ".git", ".meta-cache"}
SKIP_SUFFIXES = (".zip", ".pyc")
# MANIFEST_TARGET：包根清单在 zip 内的落位路径（装配器口径：必须落到 .codebuddy-plugin/）
MANIFEST_TARGET = ".codebuddy-plugin/plugin.json"


# ===========一、文件收集===========
def collect_files(directory: Path) -> list:
    """收集目录下全部待入包文件（跳过排除目录与后缀），路径排序保证可复现。

    Args:
        directory: 待收集的源目录。
    Returns:
        源文件绝对路径列表（按相对路径排序）。
    """
    files = []  # 待入包文件列表
    for path in sorted(directory.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(directory)  # 相对源目录的路径（判断排除项用）
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if path.name.endswith(SKIP_SUFFIXES):
            continue
        files.append(path)
    return files


# ===========二、单包装配===========
def pack_one(package_dir: Path, out_dir: Path) -> Path:
    """装配单个专家包并写出 zip（骨架 + 声明技能 + .mcp.json + 知识快照）。

    Args:
        package_dir: 该包的骨架源目录（workbuddy/experts-src/<包名>/）。
        out_dir: zip 输出目录（不存在则创建）。
    Returns:
        生成的 zip 文件路径。
    Raises:
        SystemExit: 清单缺失/字段不全、声明的技能目录缺失或 .mcp.json 缺失时终止。
    """
    #   1. 读清单：包名与版本是 zip 文件名来源，缺一不可
    manifest_path = package_dir / "plugin.json"
    if not manifest_path.is_file():
        raise SystemExit(f"[错误] 找不到清单: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))  # 包清单（name/version/skills）
    name = manifest.get("name")  # 包名（zip 根目录名与文件名前段）
    version = manifest.get("version")  # 包版本（zip 文件名后段）
    if not name or not version:
        raise SystemExit(f"[错误] 清单缺 name 或 version 字段: {manifest_path}")
    #   2. 收集装配条目：(zip 内路径, 源文件路径)，最后统一排序保证条目稳定
    entries = []  # (zip 内条目名, 源文件路径) 列表
    for path in collect_files(package_dir):  # 骨架全部文件（清单另落位 .codebuddy-plugin/）
        rel = path.relative_to(package_dir)
        target = MANIFEST_TARGET if rel.as_posix() == "plugin.json" else rel.as_posix()
        entries.append((f"{name}/{target}", path))
    if not any(entry[0] == f"{name}/{MANIFEST_TARGET}" for entry in entries):
        raise SystemExit(f"[错误] 骨架收集结果里没有清单（异常）: {package_dir}")
    #   3. 清单 skills 数组声明的每个技能目录（从插件目录拷入 skills/<技能名>/）
    for entry in manifest.get("skills", []):
        skill_name = Path(entry).name  # 技能目录名（清单条目形如 ./skills/<名>）
        skill_src = HUB_PLUGIN / "skills" / skill_name
        if not skill_src.is_dir():
            raise SystemExit(f"[错误] 声明的技能目录不存在: {skill_src}")
        for path in collect_files(skill_src):
            entries.append((f"{name}/skills/{skill_name}/{path.relative_to(skill_src).as_posix()}", path))
    #   4. MCP 网关配置（装配器口径：plugins/business-hub/.mcp.json → 包根 .mcp.json）
    mcp_src = HUB_PLUGIN / ".mcp.json"
    if not mcp_src.is_file():
        raise SystemExit(f"[错误] 找不到 MCP 配置: {mcp_src}")
    entries.append((f"{name}/.mcp.json", mcp_src))
    #   5. 知识快照整目录（镜像装配器：SNAPSHOT.md 存在才随包）
    if (KNOWLEDGE / "SNAPSHOT.md").is_file():
        for path in collect_files(KNOWLEDGE):
            entries.append((f"{name}/aquilair-knowledge/{path.relative_to(KNOWLEDGE).as_posix()}", path))
    #   6. 写 zip：条目按 zip 内路径排序（稳定可复现）、deflate、正斜杠、无目录条目
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / f"{name}-{version}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for entry_name, source in sorted(entries, key=lambda item: item[0]):
            archive.write(source, arcname=entry_name)
    return zip_path


# ===========三、模块入口===========
def main() -> int:
    """命令行入口：对每个包目录装配并产出 zip，逐个打印结果。

    Returns:
        进程退出码：0=成功，2=参数错误，1=打包失败。
    """
    parser = argparse.ArgumentParser(
        description="构建 hub 四独立专家包的 WorkBuddy 安装 zip（<包名>-<版本>.zip × N）")
    parser.add_argument("--out", required=True, type=Path, help="zip 输出目录")
    args = parser.parse_args()
    if not EXPERTS_SRC.is_dir():
        print(f"[错误] 找不到骨架源目录: {EXPERTS_SRC}", file=sys.stderr)
        return 1
    package_dirs = sorted(path for path in EXPERTS_SRC.iterdir() if path.is_dir())  # 包目录（字母序）
    if not package_dirs:
        print(f"[错误] 骨架源目录下没有包目录: {EXPERTS_SRC}", file=sys.stderr)
        return 1
    for package_dir in package_dirs:
        zip_path = pack_one(package_dir, args.out)
        size_kb = zip_path.stat().st_size // 1024  # zip 大小（KB，打印用）
        print(f"====打包完成====: {zip_path.name}（{size_kb}KB）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
