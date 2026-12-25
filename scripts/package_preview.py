#!/usr/bin/env python3
"""把 Tern 独立预览插件与根目录许可证打包为可复现的 zip、tar.gz 和 SHA256SUMS。

用法：python scripts/package_preview.py <输出目录>
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import sys
import tarfile
import tomllib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_DIR = ROOT / "tern-preview"
ARCHIVE_ROOT = "tern-preview"
ARCHIVE_STEM = "meryu-observatory-preview"

# 预览插件只包含以下六个文件；目录里出现其他文件时也视为清单漂移。
PLUGIN_FILES = (
    "plugin.toml",
    "window.luau",
    "themes/dark-meryu-observatory-preview.css",
    "themes/dark-meryu-preview.json",
    "themes/light-meryu-observatory-preview.css",
    "themes/light-meryu-preview.json",
)
ROOT_FILES = ("LICENSE", "NOTICE")
FIXED_TIME = (1980, 1, 1, 0, 0, 0)


def fail(message: str) -> "NoReturn":
    print(f"错误：{message}", file=sys.stderr)
    raise SystemExit(1)


def read_manifest() -> dict:
    path = PLUGIN_DIR / "plugin.toml"
    if not path.is_file():
        fail(f"缺少清单：{path.relative_to(ROOT)}")
    try:
        with path.open("rb") as handle:
            return tomllib.load(handle)
    except tomllib.TOMLDecodeError as error:
        fail(f"无法解析 {path.relative_to(ROOT)}：{error}")


def collect_files() -> tuple[str, dict[str, bytes]]:
    manifest = read_manifest()
    version = manifest.get("version")
    if not isinstance(version, str) or not version.strip():
        fail("tern-preview/plugin.toml 缺少非空 version")
    if any(char in version for char in '/\\:*?"<>|'):
        fail(f"version 含有不能用于文件名的字符：{version!r}")

    expected = set(PLUGIN_FILES)
    sources: list[tuple[Path, str]] = [(PLUGIN_DIR / rel, f"{ARCHIVE_ROOT}/{rel}") for rel in PLUGIN_FILES]
    sources.extend((ROOT / name, f"{ARCHIVE_ROOT}/{name}") for name in ROOT_FILES)

    missing = [
        str(path.relative_to(ROOT))
        for path, _ in sources
        if not path.is_file()
    ]
    if missing:
        fail("缺少打包所需文件：" + "、".join(missing))

    present = {
        path.relative_to(PLUGIN_DIR).as_posix()
        for path in PLUGIN_DIR.rglob("*")
        if path.is_file()
    }
    unexpected = sorted(present - expected)
    if unexpected:
        fail("tern-preview/ 含未列入打包清单的文件：" + "、".join(unexpected))

    files = {member: source.read_bytes() for source, member in sources}
    return version, files


def zip_bytes(files: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for member in sorted(files):
            entry = ZipInfo(member, date_time=FIXED_TIME)
            entry.compress_type = ZIP_DEFLATED
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, files[member], compresslevel=9)
    return buffer.getvalue()


def tar_gz_bytes(files: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb", filename="", mtime=0, compresslevel=9) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as archive:
            for member in sorted(files):
                data = files[member]
                info = tarfile.TarInfo(member)
                info.size = len(data)
                info.mtime = 0
                info.mode = 0o644
                info.uid = 0
                info.gid = 0
                info.uname = ""
                info.gname = ""
                info.type = tarfile.REGTYPE
                archive.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="写入 zip、tar.gz 与 SHA256SUMS 的目录")
    args = parser.parse_args()

    version, files = collect_files()
    archives = {
        f"{ARCHIVE_STEM}-{version}.zip": zip_bytes(files),
        f"{ARCHIVE_STEM}-{version}.tar.gz": tar_gz_bytes(files),
    }
    checksums = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n"
        for name, data in sorted(archives.items())
    )

    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    for name, data in sorted(archives.items()):
        (output / name).write_bytes(data)
    (output / "SHA256SUMS").write_text(checksums, encoding="utf-8")
    print(checksums, end="")


if __name__ == "__main__":
    main()
