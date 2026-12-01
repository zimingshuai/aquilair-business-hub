r"""同事端技能改动收集：一键把本机 Aquilair 专家的技能改动打包成回流 zip。

背景：同事（无 GitLab 账号、宿主 WorkBuddy）通过一键安装链接安装 Aquilair 专家后，
会直接修改本机技能副本（SKILL.md / references / scripts）。升级专家会覆盖本地改动，
因此收集必须发生在升级前——本脚本即「升级前最后一道动作」。

主要 Input：--out <目录>（可选，zip 输出目录；不传时输出到当前用户桌面，目录不存在
自动创建）；--all（收集全部已安装插件，默认收集 AQUILAIR_EXPERTS 清单内已安装专家）。
安装登记事实源（只读）：%USERPROFILE%\.workbuddy\plugins\installed_plugins.json，
条目键 <插件名>@<市场名>，installPath 指向技能运行时目录。
主要 Output：输出目录下 skill-changes-YYYYMMDD-HHMMSS.zip（manifest.json 指纹
清单 + payload/<专家名>/skills/<技能名>/ 全量文件），控制台中文逐步输出，
====打包完成==== 行打印 zip 的绝对路径。

运行方式（同事机通常没有装 Python）：用 WorkBuddy 自带解释器——
  "<WorkBuddy 安装目录>\binaries\python\versions\<版本>\python.exe" collect_skill_changes.py [--out <目录>] [--all]
"""

import argparse
import ctypes
import hashlib
import json
import sys
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

# AQUILAIR_EXPERTS：Aquilair 分发对象清单（默认收集范围）——同事只装了清单内的专家，
# 按需增删专家名即可扩展收集范围；登记里没有的名字自动忽略
AQUILAIR_EXPERTS = [
    "aquilair-fde",
    "fnb-inventory-analyst",
    "mfg-transfer-planner",
    "launch-poc-advisor",
    "xgimi-supply-demand-balancer",
    "aquilair-skill-forge",
]

# REGISTRY_PATH：WorkBuddy 安装登记（唯一事实源，只读不写）
REGISTRY_PATH = Path.home() / ".workbuddy" / "plugins" / "installed_plugins.json"

# EXCLUDED_DIRS / EXCLUDED_SUFFIX：收集排除项——构建缓存与字节码不参与回流
EXCLUDED_DIRS = {"__pycache__", ".meta-cache"}
EXCLUDED_SUFFIX = ".pyc"

# FOLDERID_DESKTOP：「桌面」已知文件夹的 GUID {B4BFCC3A-DB2C-424C-B029-7FE99A87C641}
# （Windows 系统协议常量，非业务配置）
FOLDERID_DESKTOP_GUID = "B4BFCC3A-DB2C-424C-B029-7FE99A87C641"


class _GUID(ctypes.Structure):
    """Windows GUID 内存结构（对应 SHGetKnownFolderPath 的 REFKNOWNFOLDERID 参数布局）。

    Input:
        Data1: 第一段 32 位无符号整数（little-endian 写入内存，与 Windows GUID 布局一致）。
        Data2: 第二段 16 位无符号整数。
        Data3: 第三段 16 位无符号整数。
        Data4: 第四段 8 字节序列（按字节序原样存储）。
    """

    _fields_ = [
        ("Data1", ctypes.c_ulong),      # 第一段 32 位
        ("Data2", ctypes.c_ushort),     # 第二段 16 位
        ("Data3", ctypes.c_ushort),     # 第三段 16 位
        ("Data4", ctypes.c_ubyte * 8),  # 第四段 8 字节
    ]


def _make_guid(guid_text: str) -> _GUID:
    """把「xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx」形 GUID 文本解析为 _GUID 结构。

    Args:
        guid_text: 连字符分隔的标准 GUID 字符串（不带花括号）。
    Returns:
        按 Windows 内存布局填好的 _GUID 实例。
    """
    hex_digits = guid_text.replace("-", "")  # 去连字符后的 32 位十六进制串
    raw = bytes.fromhex(hex_digits)  # GUID 原始字节（16 字节）
    # 前 4+2+2 段按「大端解码回文本段原值」再交给 ctypes 字段——结构体字段
    # 写内存时自身按小端落盘，恰构成 Windows GUID 的内存布局（先解码成数值，
    # 不与内存序二次叠加）；Data4 的 8 字节本就逐字节存储，原样填入。
    return _GUID(
        int.from_bytes(raw[0:4], "big"),   # Data1：文本首段原值（如 0xB4BFCC3A）
        int.from_bytes(raw[4:6], "big"),   # Data2：文本次段原值（如 0xDB2C）
        int.from_bytes(raw[6:8], "big"),   # Data3：文本三段原值（如 0x424C）
        (ctypes.c_ubyte * 8)(*raw[8:16]),  # Data4：逐字节原样
    )


class CollectError(Exception):
    """收集失败（登记缺失 / 清单内专家未安装 / 无可收集内容）——消息为中文。"""


def resolve_desktop_dir() -> Path:
    """解析当前用户的桌面目录（zip 默认输出位置）。

    Windows 经 shell32.SHGetKnownFolderPath 读取「桌面」已知文件夹
    （跟随用户重定向后的真实桌面）；非 Windows 用固定约定路径 home/Desktop。

    Returns:
        桌面目录路径（是否已存在不作保证，由调用方负责创建）。
    Raises:
        CollectError: Windows 上系统调用失败（HRESULT 非 0，无法定位桌面）。
    """
    if sys.platform != "win32":
        return Path.home() / "Desktop"  # 非 Windows：固定约定路径
    # path_ptr：系统分配的桌面路径字符串指针（用完须 CoTaskMemFree 释放）
    path_ptr = ctypes.c_void_p()
    result = ctypes.windll.shell32.SHGetKnownFolderPath(
        ctypes.byref(_make_guid(FOLDERID_DESKTOP_GUID)), 0, None, ctypes.byref(path_ptr)
    )
    if result != 0:
        raise CollectError("解析桌面目录失败（SHGetKnownFolderPath HRESULT=0x%08X）"
                           "——请用 --out 显式指定输出目录" % (result & 0xFFFFFFFF))
    try:
        return Path(ctypes.cast(path_ptr, ctypes.c_wchar_p).value)
    finally:
        ctypes.windll.ole32.CoTaskMemFree(path_ptr)  # 释放系统分配的路径缓冲


def is_excluded(path: Path) -> bool:
    """判断路径是否属于收集排除项。

    Args:
        path: 待判断的文件或目录路径。
    Returns:
        True 表示应排除（构建缓存 / 字节码 / 元缓存）。
    """
    return any(part in EXCLUDED_DIRS for part in path.parts) or path.suffix == EXCLUDED_SUFFIX


def sha256_of(path: Path) -> str:
    """计算文件 sha256 指纹（分块读取，兼容大文件）。

    Args:
        path: 文件路径。
    Returns:
        十六进制 sha256 字符串。
    """
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_registry() -> Dict[str, List[dict]]:
    """读取 WorkBuddy 安装登记并返回插件条目映射。

    Returns:
        installed_plugins.json 的 plugins 字段（键 <插件名>@<市场名>，值条目列表）。
    Raises:
        CollectError: 登记文件不存在或不是合法 JSON（登记被损坏，无法定位技能）。
    """
    if not REGISTRY_PATH.is_file():
        raise CollectError("安装登记不存在：%s（本机可能从未安装过任何插件）" % REGISTRY_PATH)
    try:
        data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        return data["plugins"]
    except (ValueError, KeyError) as exc:
        raise CollectError("安装登记不是预期 JSON 结构（%s）：%s" % (REGISTRY_PATH, exc))


def resolve_experts(registry: Dict[str, List[dict]], collect_all: bool) -> List[Tuple[str, str, dict]]:
    """从登记解析待收集专家：默认清单内专家，--all 为全部已安装插件。

    Args:
        registry: read_registry 返回的插件条目映射。
        collect_all: True 表示 --all（收集全部），False 只收集 AQUILAIR_EXPERTS 清单内专家。
    Returns:
        命中的 (插件名, 市场名, 登记条目) 列表（保持登记键顺序）。
    Raises:
        CollectError: 默认模式下清单内专家一个都不在登记里（可能尚未安装）。
    """
    hits: List[Tuple[str, str, dict]] = []  # 命中的 (插件名, 市场名, 条目) 三元组
    for key, entries in registry.items():
        plugin_name, _, market = key.rpartition("@")
        if not collect_all and plugin_name not in AQUILAIR_EXPERTS:
            continue
        hits.append((plugin_name, market, entries[0]))
    if not hits and not collect_all:
        raise CollectError("登记里找不到任何清单内专家（%s），可能尚未安装——"
                           "请先用一键安装链接安装后再收集" % "、".join(AQUILAIR_EXPERTS))
    return hits


def collect_files(install_path: Path) -> List[Path]:
    """收集 installPath/skills/ 下全部待打包文件（排除构建缓存类）。

    Args:
        install_path: 专家运行时目录（登记 installPath）。
    Returns:
        文件路径列表（按路径排序，保证 manifest 与 zip 内容稳定）。
    Raises:
        CollectError: installPath 不存在（登记与磁盘不一致，目录可能已被清理）。
    """
    if not install_path.is_dir():
        raise CollectError("installPath 不存在（登记与磁盘不一致）：%s" % install_path)
    skills_dir = install_path / "skills"
    if not skills_dir.is_dir():
        return []  # 无 skills/ 目录的插件不属于技能分发对象，跳过
    return sorted(p for p in skills_dir.rglob("*") if p.is_file() and not is_excluded(p))


def build_zip(experts: Dict[str, dict], out_dir: Path) -> Path:
    """把收集结果写成回流 zip（manifest 指纹清单 + payload 全量文件）。

    Args:
        experts: 专家名 -> {"market","version","install_path","files"} 预收集结果
            （files 在本函数内逐文件补齐 sha256 指纹）。
        out_dir: zip 输出目录（调用方保证已存在）。
    Returns:
        写好的 zip 文件路径（位于输出目录，默认为当前用户桌面）。
    """
    zip_path = out_dir / ("skill-changes-%s.zip" % datetime.now().strftime("%Y%m%d-%H%M%S"))
    manifest = {"collected_at": datetime.now().isoformat(), "experts": experts}
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, entry in experts.items():
            install_path = Path(entry["install_path"])
            for file_path in collect_files(install_path):
                rel = file_path.relative_to(install_path / "skills")
                rel_posix = rel.as_posix()  # 技能内相对路径（正斜杠，跨平台一致）
                experts[name]["files"][rel_posix] = sha256_of(file_path)
                # payload 内路径与 manifest 键对齐：payload/<专家>/skills/<技能内相对路径>
                zf.write(file_path, "payload/%s/skills/%s" % (name, rel_posix))
        zf.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    return zip_path


def main() -> int:
    """收集入口：读登记 -> 解析专家 -> 逐专家收集 -> 打包 zip -> 打印提示。

    Returns:
        进程退出码：成功 0，收集失败 1。
    """
    parser = argparse.ArgumentParser(description="收集本机 Aquilair 专家技能改动为回流 zip（升级专家前运行）")
    parser.add_argument("--out", default=None, help="zip 输出目录（默认当前用户桌面；目录不存在会自动创建）")
    parser.add_argument("--all", action="store_true", help="收集全部已安装插件（默认只收集 Aquilair 专家清单）")
    args = parser.parse_args()
    print("====读取安装登记====: %s" % REGISTRY_PATH)
    try:
        # out_dir：zip 输出目录（--out 指定或默认当前用户桌面），不存在则创建
        out_dir = Path(args.out) if args.out else resolve_desktop_dir()
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise CollectError("输出目录创建失败（%s）：%s" % (out_dir, exc))
        registry = read_registry()
        entries = resolve_experts(registry, args.all)
        experts: Dict[str, dict] = {}  # 专家名 -> manifest 条目（market/version/install_path/files）
        for plugin_name, market, entry in entries:
            files = collect_files(Path(entry["installPath"]))
            if not files:
                print("====跳过无技能目录====: %s@%s（installPath 下无 skills/，非技能分发对象）"
                      % (plugin_name, market))
                continue
            experts[plugin_name] = {"market": market, "version": entry.get("version", ""),
                                    "install_path": entry["installPath"], "files": {}}
            print("====收集专家====: %s@%s v%s（%d 个文件）"
                  % (plugin_name, market, entry.get("version", ""), len(files)))
        if not experts:
            raise CollectError("清单内专家均无 skills/ 目录，无可收集内容——请确认安装的是 Aquilair 专家包")
        zip_path = build_zip(experts, out_dir)
        total = sum(len(e["files"]) for e in experts.values())
        print("====打包完成====: %s（专家 %d 个，文件 %d 个，%.1f KB）"
              % (zip_path.resolve(), len(experts), total, zip_path.stat().st_size / 1024))
        print("把此文件通过飞书发给 字帅；注意：收集之后、对方合入之前，不要升级专家（升级会覆盖本地改动）。")
        return 0
    except CollectError as exc:
        print("====收集失败====: %s" % exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
