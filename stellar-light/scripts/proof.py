"""检查本地可信手绘 SVG，并生成盲评图。只识别常规 CSS 写法，不是安全过滤器。"""

import json
import random
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

USAGE = "用法：proof.py check 文件...\n      proof.py blind 输出目录 文件..."
URL = re.compile(r'''\burl\(\s*(['"]?)(.*?)\1\s*\)''', re.I | re.S)


class Drawing(ET.TreeBuilder):
    def doctype(self, name, pubid, system):
        raise ValueError("不支持 DOCTYPE 声明")

    def pi(self, target, text):
        raise ValueError(f"不支持 XML 处理指令：{target}")


def check(data):
    try:
        root = ET.fromstring(data, parser=ET.XMLParser(target=Drawing()))
    except ET.ParseError as error:
        line, column = error.position
        raise ValueError(f"XML 格式错误（第 {line} 行，第 {column + 1} 列）") from error
    except LookupError as error:
        raise ValueError("未知 XML 编码") from error
    if root.tag not in ("svg", "{http://www.w3.org/2000/svg}svg"):
        raise ValueError("根元素必须是 SVG")
    ids = set()
    refs = set()

    def reference(value):
        value = value.strip()
        if not value.startswith("#") or len(value) == 1:
            raise ValueError(f"只允许文件内的 #ID 引用：{value!r}")
        refs.add(value[1:])

    def css(value):
        value = re.sub(r"/\*.*?\*/", "", value, flags=re.S)
        if re.search(r"@import\b", value, re.I):
            raise ValueError("禁止导入样式表")
        for match in URL.finditer(value):
            reference(match[2])

    for node in root.iter():
        tag = node.tag.rpartition("}")[2].lower()
        if tag in {"script", "image", "feimage", "foreignobject"}:
            raise ValueError(f"禁止元素：<{tag}>")
        if tag == "style":
            css("".join(node.itertext()))
        for attr, value in node.items():
            name = attr.rpartition("}")[2].lower()
            if name.startswith("on") or name in {"src", "base"}:
                raise ValueError(f"禁止属性：{attr}")
            if name == "id":
                if not value or re.search(r"\s", value):
                    raise ValueError(f"无效 ID：{value!r}")
                if value in ids:
                    raise ValueError(f"重复 ID：{value}")
                ids.add(value)
            elif name == "href":
                reference(value)
            elif name == "style" or "url" in value.lower():
                css(value)
    missing = refs - ids
    if missing:
        raise ValueError("引用的 ID 不存在：" + "、".join(sorted(missing)))


def label(number):
    result = ""
    while number:
        number, digit = divmod(number - 1, 26)
        result = chr(65 + digit) + result
    return result + ".png"


def render(data):
    # 不将源路径传给渲染器，只保留 PNG 解码所需的关键块，舍弃文本等元数据。
    png = subprocess.run(
        ["resvg", "--width", "360", "--resources-dir", ".", "-", "-c"],
        input=data, stdout=subprocess.PIPE, check=True,
    ).stdout
    result = bytearray(png[:8])
    pos = 8
    while pos < len(png):
        end = pos + 12 + int.from_bytes(png[pos:pos + 4], "big")
        if png[pos + 4:pos + 8] in (b"IHDR", b"PLTE", b"tRNS", b"IDAT", b"IEND"):
            result.extend(png[pos:end])
        pos = end
    return result


def blind(out, drawings):
    key = out.with_name(out.name + ".key.json")
    for path in (out, key):
        if path.exists() or path.is_symlink():
            raise ValueError(f"拒绝覆盖：{path}")
    random.SystemRandom().shuffle(drawings)
    images = {}
    sources = {}
    for index, (source, data) in enumerate(drawings, 1):
        name = label(index)
        try:
            images[name] = render(data)
        except subprocess.CalledProcessError as error:
            raise ValueError(f"{source}：resvg 渲染失败") from error
        sources[name] = str(source.absolute())
    out.mkdir(parents=True)
    with key.open("x", encoding="utf-8") as stream:
        json.dump(sources, stream, ensure_ascii=False, indent=4)
    for name, image in images.items():
        with (out / name).open("xb") as stream:
            stream.write(image)
    print(f"盲评图：{out}，对照表：{key}（请勿分发）")


def main(args):
    if args in (["-h"], ["--help"]):
        print(__doc__, USAGE, sep="\n")
        return 0
    match args:
        case ["check", _, *_]:
            out, files = None, args[1:]
        case ["blind", directory, _, *_]:
            out, files = Path(directory), args[2:]
        case _:
            print(USAGE, file=sys.stderr)
            return 2
    drawings = []
    failed = False
    for source in map(Path, files):
        try:
            data = source.read_bytes()
            check(data)
        except (ValueError, OSError) as error:
            print(f"{source}：检查失败：{error}", file=sys.stderr)
            failed = True
        else:
            if out is not None:
                drawings.append((source, data))
    if failed:
        return 1
    if out is None:
        print(f"检查通过：{len(files)} 个文件")
    else:
        try:
            blind(out, drawings)
        except (OSError, ValueError) as error:
            print(f"生成盲评图失败：{error}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
