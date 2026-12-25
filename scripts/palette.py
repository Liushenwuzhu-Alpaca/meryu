"""把共享色板解析为各宿主可直接映射的昼夜角色。"""

import json
import re
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "palette.json"


def _unique(pairs: list) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"palette.json: 重复字段 {key}")
        result[key] = value
    return result


def resolve(value: str, colors: dict) -> str:
    """色名只引用本模式的基础色，不能跨模式取色。"""
    if not value.startswith("#"):
        if value not in colors:
            raise ValueError(f"palette.json: 未定义的色名 {value}")
        value = colors[value]
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError(f"palette.json: 需要 #RRGGBB，得到 {value!r}")
    return value


def flatten(color: str, under: str) -> str:
    """把 #RRGGBBAA 合成到不透明底色，供不支持透明度的控件与对比度审计使用。"""
    if len(color) != 9:
        return color
    alpha = int(color[7:], 16) / 255
    channels = (round(int(color[i:i + 2], 16) * alpha + int(under[i:i + 2], 16) * (1 - alpha))
                for i in (1, 3, 5))
    return "#" + "".join(f"{c:02X}" for c in channels)


def _lum(color: str) -> float:
    channels = []
    for i in (1, 3, 5):
        c = int(color[i:i + 2], 16) / 255
        channels.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast(a: str, b: str) -> float:
    """WCAG 2.x 相对对比度，半透明色须先按实际背景合成。"""
    light, dark = sorted((_lum(a), _lum(b)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def _palette(config: dict, mode: str) -> dict:
    base = config[mode]
    v = {key: resolve(value, base) for key, value in base.items()}
    syntax = {role: v[key] for role, key in config["syntax"].items()}
    detail = {
        "documentation": flatten(syntax["variable"] + "33", syntax["comment"]),
        "parameter": flatten(syntax["punctuation"] + "55", syntax["variable"]),
        "call": flatten(syntax["punctuation"] + "55", syntax["function"]),
    }
    effects = {}
    for role, layer in config["layers"].items():
        if not re.fullmatch(r"[0-9A-Fa-f]{2}", layer[mode]):
            raise ValueError(f"palette.json: {mode} 的 {role} 需要两位十六进制透明度")
        color = v[layer["source"]] + layer[mode]
        effects[role] = flatten(color, v[layer["over"]]) if "over" in layer else color
    effects["raised"] = v["raise"] if mode == "dark" else flatten(v["sky"] + "52", v["chrome"])
    effects["shadow"] = v["shell"] + "B3" if mode == "dark" else v["inkSoft"] + "30"
    terminal = config["terminal"][mode]
    if len(terminal["ansi"]) != 16:
        raise ValueError(f"palette.json: {mode} 需要 16 个 ANSI 色")
    for ref in (*terminal["ansi"], terminal["cursor"]):
        resolve(ref, v)
    return {"mode": mode, "vars": v, "syntax": syntax, "detail": detail, "effects": effects,
            "ansi": terminal["ansi"], "cursor": terminal["cursor"]}


def load_palettes(path: Path = SOURCE) -> dict:
    config = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)
    return {mode: _palette(config, mode) for mode in ("dark", "light")}


PALETTES = load_palettes()
