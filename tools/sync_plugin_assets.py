"""插件自包含资产同步：把共享技能主本、MCP 网关配置与知识库快照同步到各插件副本。

主要 Input：无参数（脚本位于仓库根 tools/ 下，自动取上级为仓库根）；--check 为唯一开关。
主要 Output：五个专家包内的分发副本（插件位于 plugins/ 下）——共享技能 aquilair-data-delivery
（fnb/mfg/launch 三包）、`.mcp.json`（fnb/mfg/launch/xgimi 四包）与 `aquilair-knowledge/`
（五个包）；--check 模式只比对不写入，存在漂移时退出码 1 并打印待同步清单。

设计纪律：
  - 主本唯一：副本上直接改会被下次同步覆盖；要改只能改主本（仓库根 .mcp.json、
    plugins/aquilair-data-delivery/skills/aquilair-data-delivery/、仓库根 aquilair-knowledge/）。
  - 副本与主本同源同步：改主本后重跑本脚本；发版门禁跑 --check 防漂移（主本改了副本没同步即拦截）。
"""

import filecmp
import shutil
import sys
from pathlib import Path

# SYNC_PAIRS：(主本路径, 副本路径) 同步清单——文件级或整目录；表驱动，与目标结构一一对应
# （插件目录统一在 plugins/ 下，主本路径为仓库根相对）
SYNC_PAIRS: list[tuple[Path, Path]] = [
    # 一、共享技能主本 -> 三个专家包副本
    (Path("plugins/aquilair-data-delivery/skills/aquilair-data-delivery"), Path("plugins/fnb-inventory-analyst/skills/aquilair-data-delivery")),
    (Path("plugins/aquilair-data-delivery/skills/aquilair-data-delivery"), Path("plugins/mfg-transfer-planner/skills/aquilair-data-delivery")),
    (Path("plugins/aquilair-data-delivery/skills/aquilair-data-delivery"), Path("plugins/launch-poc-advisor/skills/aquilair-data-delivery")),
    # 二、仓库根 .mcp.json（MCP 网关配置主本）-> 四个业务包副本（reflow-courier 纯本地不带）
    (Path(".mcp.json"), Path("plugins/fnb-inventory-analyst/.mcp.json")),
    (Path(".mcp.json"), Path("plugins/mfg-transfer-planner/.mcp.json")),
    (Path(".mcp.json"), Path("plugins/launch-poc-advisor/.mcp.json")),
    (Path(".mcp.json"), Path("plugins/xgimi-supply-demand-balancer/.mcp.json")),
    # 三、知识库快照主本 -> 五个专家包副本
    (Path("aquilair-knowledge"), Path("plugins/fnb-inventory-analyst/aquilair-knowledge")),
    (Path("aquilair-knowledge"), Path("plugins/mfg-transfer-planner/aquilair-knowledge")),
    (Path("aquilair-knowledge"), Path("plugins/launch-poc-advisor/aquilair-knowledge")),
    (Path("aquilair-knowledge"), Path("plugins/xgimi-supply-demand-balancer/aquilair-knowledge")),
    (Path("aquilair-knowledge"), Path("plugins/reflow-courier/aquilair-knowledge")),
]


# ===========一、同步与比对==========
def sync_pair(src: Path, dst: Path, check_only: bool) -> bool:
    """同步单个文件或目录到专家包内目标位置（幂等：内容一致则跳过）。

    Args:
        src: 仓库根下的主本路径（文件或目录）。
        dst: 专家包内的副本目标路径。
        check_only: True 只比对不写入。
    Returns:
        副本与主本是否一致（check_only 语义下即「无漂移」）。
    Raises:
        FileNotFoundError: 主本路径不存在（同步清单失效，须修清单）。
    """
    if not src.exists():
        raise FileNotFoundError(f"同步主本不存在，请检查 SYNC_PAIRS 清单: {src}")
    #   1. 比对：文件用逐字节内容比对；目录用两侧文件清单对称 + 逐文件内容比对
    if src.is_file():
        in_sync = dst.is_file() and filecmp.cmp(src, dst, shallow=False)
    else:
        src_names = _walk_names(src)
        dst_names = _walk_names(dst) if dst.is_dir() else []
        in_sync = src_names == dst_names and all(
            filecmp.cmp(src / name, dst / name, shallow=False) for name in src_names
        )
    #   2. 落盘：check 模式到此为止，仅返回比对结论
    if in_sync or check_only:
        return in_sync
    if dst.is_dir():
        shutil.rmtree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    else:
        shutil.copy2(src, dst)
    return True


def _walk_names(directory: Path) -> list[str]:
    """收集目录内全部相对文件名，供整树比对。

    Args:
        directory: 待收集的目录路径。
    Returns:
        相对路径文件名列表（正斜杠分隔，跨平台一致）。
    """
    return [
        str(p.relative_to(directory)).replace("\\", "/")
        for p in sorted(directory.rglob("*"))
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"
    ]


# ===========二、模块入口==========
def main() -> int:
    """同步入口：逐对同步或比对，打印中文结果并给出退出码。

    Returns:
        进程退出码——--check 模式下存在漂移返回 1，否则 0。
    """
    check_only = "--check" in sys.argv[1:]
    # repo_root：仓库根（脚本位于 tools/ 下，取上一级）
    repo_root = Path(__file__).resolve().parent.parent
    drifted: list[str] = []
    for src_rel, dst_rel in SYNC_PAIRS:
        src, dst = repo_root / src_rel, repo_root / dst_rel
        if not sync_pair(src, dst, check_only):
            drifted.append(f"{src_rel} -> {dst_rel}")
    if check_only:
        if drifted:
            print("====插件资产漂移====（重跑 python tools/sync_plugin_assets.py 同步）:")
            for item in drifted:
                print(f"  {item}")
            return 1
        print(f"====插件资产一致====: {len(SYNC_PAIRS)} 项同步物与主本无漂移")
        return 0
    print(f"====插件资产同步完成====: {len(SYNC_PAIRS) - len(drifted)} 项写入, {len(drifted)} 项漂移已覆盖")
    return 0


if __name__ == "__main__":
    sys.exit(main())
