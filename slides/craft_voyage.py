#!/usr/bin/env python3
"""Meryu Slides · Voyage 星野长卷双态全量资产生成器（V13 · 暗色夜漆 + 白昼矿彩宣纸封顶精修）。

单一几何真相源（SSoT）：
- 暗色（v-*.svg）：夜色哑光漆底 + 古金/冰青/暮梅干爽矿彩掐丝，所有装饰严守安全版心外沿；
- 亮色（vl-*.svg）：白昼温润宣纸 + 青金石靛/孔雀石青/赤铜古金/朱砂矿彩绘卷，
  含从 1.svg / 2.svg / 4.svg 按语义图层派生的白昼矿彩封面与章节扉页（vl-scene-*.svg），
  以及双态无气刷、两端收锋的纺锤与织丝（v-/vl-spindle.svg、thread.svg、thread-sub.svg）。
"""

from pathlib import Path
import math
import random
import re

OUT_DIR = Path(__file__).resolve().parent

DARK = {
    "prefix": "v-",
    "light": False,
    "bg_deep": "#081122",
    "bg_velvet": "#0b162c",
    "corner_cut": "#091326",
    "lacquer_n": "#0e1b35",
    "lacquer_s": "#19142b",
    "crest_fill": "#0e1b35",
    "crest_shadow": "#091326",
    "crest_active_outer": "#081122",
    "crest_active_inner": "#132444",
    "crest_active_gold": "#e5c17b",
    "crest_active_gold_hi": "#f8e4b6",
    "crest_active_celadon": "#86ded8",
    "crest_active_celadon_hi": "#cff6f2",
    "crest_active_celadon_deep": "#2b7485",
    "crest_active_plum": "#755f8b",
    "crest_active_peach": "#f2cba2",
    "crest_active_matte": "#d9b36c",
    "gold": "#e5c17b",
    "gold_light": "#f8e4b6",
    "gold_matte": "#d9b36c",
    "gold_deep": "#9a7b45",
    "celadon": "#86ded8",
    "celadon_light": "#cff6f2",
    "celadon_deep": "#2b7485",
    "peach": "#f2cba2",
    "plum": "#755f8b",
    "plum_deep": "#373256",
    "rose": "#dc8f85",
    "rose_light": "#f6c6bc",
    "silver": "#9eb4cc",
    "silver_hi": "#b8cbe0",
    "silver_dot": "#c7d8ea",
    "silver_dim": "#9db4ce",
    "star_core": "#ffffff",
    "dust_neutral": "#e8edf5",
    "moon_bg": "#081122",
    "moon_ring": "#e5c17b",
    "ribbon_main": ["#1c3c62", "#2e8e9c", "#7cdcd6", "#9e8fd4", "#efc69c"],
    "ribbon_under": ["#282f5c", "#695d9c", "#489eaa", "#d8a898"],
    "ribbon_stroke": "#cff6f2",
    "ribbon_thread": "#cff6f2",
    "ribbon_thread_gold": "#f8e4b6",
    "ribbon_rim": "#f8e4b6",
    "shuttle_dark": "#081122",
    "shuttle_gold": "#d9b36c",
    "shuttle_star": "#f8e4b6",
    "city_mtn_fill": "#111f3b",
    "city_arch_fill": "#0a1428",
    "city_spire_fill": "#0c1830",
    "city_window": "#f8e4b6",
    "colophon_mtn": "#0b162c",
    "quiet_mtn": "#0c1830",
    "leaf_main_fill": "#cff6f2",
    "leaf_main_op": 0.78,
    "leaf_sub_fill": "#86ded8",
    "leaf_seal_fill": "#f6c6bc",
    "star_full_fill": "#d9b36c",
    "star_full_stroke": "#f8e4b6",
    "star_full_inner": "#f8e4b6",
    "star_full_core": "#ffffff",
    "spindle_grad": ["#8884dc", "#3cc7c4", "#7cdcd6", "#e5c17b"],
    "spindle_sub": ["#695d9c", "#2b7485", "#d9b36c"],
    "thread_grad": ["#7d78c8", "#34b8ba", "#86ded8", "#e5c17b"],
}

LIGHT = {
    "prefix": "vl-",
    "light": True,
    "bg_deep": "#faf9f3",          # 宣纸暖白空心底
    "bg_velvet": "#edf3f8",        # 轻冰川矿纸底
    "corner_cut": "#f7f8f3",       # 与白昼画布齐平的角切底色
    "lacquer_n": "#edf4f8",        # 冰川矿青宣纸漆版底
    "lacquer_s": "#fbf5f2",        # 极浅微绯宣纸底（去脏粉感）
    "crest_fill": "#f2f6fa",       # 常规步骤星牌：素瓷冷宣纸面
    "crest_shadow": "#dce7f2",     # 星牌左半干爽矿蓝切影
    # 激活态星牌：清朗饱满的青金石钴蓝矿彩（彻底告别“黑洞感”）
    "crest_active_outer": "#234a80",
    "crest_active_inner": "#2d5c9a",
    "crest_active_gold": "#e2b660",
    "crest_active_gold_hi": "#fae4b0",
    "crest_active_celadon": "#78ded8",
    "crest_active_celadon_hi": "#d8f8f5",
    "crest_active_celadon_deep": "#1b7c8e",
    "crest_active_plum": "#695c9c",
    "crest_active_peach": "#efb984",
    "crest_active_matte": "#d9a448",
    "gold": "#a46720",             # 赤铜古金主线条
    "gold_light": "#c4812b",       # 亮赤金高光笔触
    "gold_matte": "#b87624",       # 实体哑光赤金填色
    "gold_deep": "#784912",        # 深古铜
    "celadon": "#0d7b87",          # 深孔雀石矿青
    "celadon_light": "#1e9ca8",    # 明孔雀青
    "celadon_deep": "#185d70",     # 苍青石切面
    "peach": "#de9258",            # 暖杏桃矿彩晨光坡
    "plum": "#6d5b9c",             # 矿石鸢尾紫背光坡
    "plum_deep": "#5b5386",        # 轻鸢尾尖塔背光面（柔和空气透视）
    "rose": "#b03f36",             # 茜素朱砂警示主色
    "rose_light": "#c85549",       # 明朱砂
    "silver": "#4c6c8e",           # 青灰铜版银
    "silver_hi": "#345478",        # 深青银轮廓
    "silver_dot": "#26476b",       # 实心银青点
    "silver_dim": "#4a6485",       # 高对比度退后虚环青灰（>= 4.5:1）
    "star_core": "#1b3a66",        # 深青金石星芯点睛
    "dust_neutral": "#557496",     # 纸面微星尘
    "moon_bg": "#faf9f3",          # 月相暗面：素宣纸
    "moon_ring": "#8f5719",        # 月相外环：深赤铜金
    "ribbon_main": ["#2b608e", "#168696", "#45b2bc", "#7468a8", "#dc9458"],
    "ribbon_under": ["#58709e", "#7d6eaa", "#3b98a8", "#cf8c70"],
    "ribbon_stroke": "#1f6c7d",
    "ribbon_thread": "#fbf9f2",
    "ribbon_thread_gold": "#f7dca0",
    "ribbon_rim": "#b87624",
    "shuttle_dark": "#264c82",     # 青金石钴蓝金梭（去纯黑块）
    "shuttle_gold": "#cf943a",
    "shuttle_star": "#b87624",
    "city_mtn_fill": "#dce7f2",    # 空气透视远山冷矿纸底
    "city_arch_fill": "#6a84a2",   # 天青靛灰拱廊（雾中远景）
    "city_spire_fill": "#4b6990",  # 青金石灰蓝尖塔（雾中远景，非黑块）
    "city_window": "#f8dfa6",      # 暖金窗缝
    "colophon_mtn": "#e4edf5",     # 尾页远山淡靛宣纸
    "quiet_mtn": "#e5eef6",        # 静谧版远山
    "leaf_main_fill": "#117a86",
    "leaf_main_op": 0.72,
    "leaf_sub_fill": "#2a96a3",
    "leaf_seal_fill": "#b8443b",
    "star_full_fill": "#c4842c",
    "star_full_stroke": "#8a5216",
    "star_full_inner": "#e2ab52",
    "star_full_core": "#fffaf0",
    "spindle_grad": ["#224c88", "#0e7f8c", "#2d9da8", "#b37322"],
    "spindle_sub": ["#5d5594", "#1b6a82", "#a46720"],
    "thread_grad": ["#224c88", "#0e7f8c", "#2d9da8", "#b37322"],
}


def f(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


def star4(cx: float, cy: float, r_long: float, r_short: float, fill: str, opacity: float = 1.0) -> str:
    """干爽尖锐四芒星（实体填色、零虚边模糊）。"""
    op = f' opacity="{f(opacity)}"' if opacity < 0.999 else ""
    d = (
        f"M{f(cx)} {f(cy - r_long)}"
        f"Q{f(cx + r_short * 0.16)} {f(cy - r_short * 0.16)} {f(cx + r_short)} {f(cy)}"
        f"Q{f(cx + r_short * 0.16)} {f(cy + r_short * 0.16)} {f(cx)} {f(cy + r_long)}"
        f"Q{f(cx - r_short * 0.16)} {f(cy + r_short * 0.16)} {f(cx - r_short)} {f(cy)}"
        f"Q{f(cx - r_short * 0.16)} {f(cy - r_short * 0.16)} {f(cx)} {f(cy - r_long)}Z"
    )
    return f'<path d="{d}" fill="{fill}"{op}/>'


def save_svg(t: dict, name: str, w: int, h: int, defs: str, body: str, par: str = "xMidYMid meet") -> None:
    d = f"<defs>{defs}</defs>" if defs else ""
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'preserveAspectRatio="{par}" fill="none">{d}{body}</svg>\n'
    )
    (OUT_DIR / f"{t['prefix']}{name}").write_text(svg, encoding="utf-8")


def build_light_scenes() -> None:
    """从 1.svg / 2.svg / 4.svg 按语义图层派生白昼宣纸矿彩扉页（vl-scene-1/2/4.svg）。

    100% 保留原构图、山川星盘与星野笔触，将夜空/暗海/反白金青线逐层重映射到
    「晨星暖宣纸天穹 + 青金石/鸢尾矿彩远山 + 孔雀青与赤铜古金蚀刻星轨」。
    """
    grad_replacements = {
        "sky": (
            '<radialGradient id="sky" cx="{cx}" cy="{cy}" r="60%">'
            '<stop offset="0" stop-color="#fff4d4"/>'
            '<stop offset="0.18" stop-color="#f2dac2"/>'
            '<stop offset="0.38" stop-color="#dae7f2"/>'
            '<stop offset="0.65" stop-color="#eef4f8"/>'
            '<stop offset="1" stop-color="#faf8f1"/>'
            "</radialGradient>"
        ),
        "sea": (
            '<linearGradient id="sea" x2="40%" y2="90%">'
            '<stop stop-color="#96c1d6"/>'
            '<stop offset=".62" stop-color="#4e99ad"/>'
            '<stop offset="1" stop-color="#2c5985"/>'
            "</linearGradient>"
        ),
        "land": (
            '<linearGradient id="land" x2="0" y2="1">'
            '<stop offset="0.0" stop-color="#efd2a2"/>'
            '<stop offset="0.25" stop-color="#d29a7c"/>'
            '<stop offset="0.5" stop-color="#7c739e"/>'
            '<stop offset="0.75" stop-color="#42628b"/>'
            '<stop offset="1.0" stop-color="#2a4770"/>'
            "</linearGradient>"
        ),
        "water": (
            '<linearGradient id="water" x2="0" y2="1">'
            '<stop offset="0.0" stop-color="#fff6dd"/>'
            '<stop offset="0.3333333333333333" stop-color="#6ac7c5"/>'
            '<stop offset="0.6666666666666666" stop-color="#4a7fa9"/>'
            '<stop offset="1.0" stop-color="#2e517d"/>'
            "</linearGradient>"
        ),
        "cliff": (
            '<linearGradient id="cliff" x2="0" y2="1">'
            '<stop offset="0.0" stop-color="#8d7fa8"/>'
            '<stop offset="0.5" stop-color="#4c6790"/>'
            '<stop offset="1.0" stop-color="#2b4872"/>'
            "</linearGradient>"
        ),
        "silk": (
            '<linearGradient id="silk" x2="0" y2="1">'
            '<stop offset="0.0" stop-color="#225285"/>'
            '<stop offset="0.25" stop-color="#118694"/>'
            '<stop offset="0.5" stop-color="#54bfc6"/>'
            '<stop offset="0.75" stop-color="#776aad"/>'
            '<stop offset="1.0" stop-color="#df9356"/>'
            "</linearGradient>"
        ),
    }

    stroke_map = {
        "#f9d694": "#a4671e",
        "#b9e8ef": "#147e8c",
        "#405274": "#526f94",
        "#0b162d": "#26436e",
    }
    fill_map = {
        "#f9d694": "#b97924",
        "#b9e8ef": "#1f8f9c",
        "#0b162d": "#26436e",
        "#405274": "#567396",
        "#6c6388": "#78709c",
        "#786380": "#83769f",
        "#926f90": "#9a82a6",
        "#815f84": "#88769f",
        "#49496f": "#5a6e96",
        "#485075": "#566c94",
        "#242945": "#3c5680",
        "#192640": "#324d78",
        "#f5d9bb": "#e5b684",
        "#ffd4ad": "#e2aa74",
        "#fff6b8": "#fffdf2",
        "#ffffcd": "#fffef6",
        "#fffada": "#fffef6",
        "#fffcdc": "#fffef6",
    }

    for src_name, dst_name in (
        ("1.svg", "vl-scene-1.svg"),
        ("2.svg", "vl-scene-2.svg"),
        ("4.svg", "vl-scene-4.svg"),
    ):
        raw = (OUT_DIR / src_name).read_text(encoding="utf-8")

        def repl_grad(m: re.Match) -> str:
            block = m.group(0)
            gid = m.group(1)
            if gid == "sky":
                cx_m = re.search(r'cx="([^"]+)"', block)
                cy_m = re.search(r'cy="([^"]+)"', block)
                return grad_replacements["sky"].format(
                    cx=cx_m.group(1) if cx_m else "70%",
                    cy=cy_m.group(1) if cy_m else "60%",
                )
            return grad_replacements.get(gid, block)

        out = re.sub(
            r'<(?:linearGradient|radialGradient)[^>]*id="([^"]+)"[^>]*>.*?</(?:linearGradient|radialGradient)>',
            repl_grad,
            raw,
            flags=re.S,
        )

        # 精确区分 fill 与 stroke 替换（保留渐变内已完成的新色）
        def repl_attr(m: re.Match) -> str:
            attr, hexcol = m.group(1), m.group(2).lower()
            table = stroke_map if attr == "stroke" else fill_map
            return f'{attr}="{table.get(hexcol, hexcol)}"'

        out = re.sub(r'(fill|stroke)="(#[0-9a-fA-F]{6})"', repl_attr, out)
        (OUT_DIR / dst_name).write_text(out, encoding="utf-8")


def build_atlas_canvas(t: dict) -> None:
    """整页星野长卷画布（1600x900）：所有装饰严守版心外安全边角，零穿字、零压页码。"""
    rng = random.Random(8091)
    rm = t["ribbon_main"]
    ru = t["ribbon_under"]

    defs = f"""
    <linearGradient id="ribbonMain" x1="1330" y1="28" x2="1600" y2="152" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{rm[0]}" stop-opacity="0"/>
      <stop offset=".16" stop-color="{rm[1]}" stop-opacity=".86"/>
      <stop offset=".54" stop-color="{rm[2]}" stop-opacity=".92"/>
      <stop offset=".80" stop-color="{rm[3]}" stop-opacity=".84"/>
      <stop offset="1" stop-color="{rm[4]}" stop-opacity=".88"/>
    </linearGradient>
    <linearGradient id="ribbonUnder" x1="1360" y1="10" x2="1600" y2="124" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{ru[0]}" stop-opacity="0"/>
      <stop offset=".24" stop-color="{ru[1]}" stop-opacity=".68"/>
      <stop offset=".68" stop-color="{ru[2]}" stop-opacity=".72"/>
      <stop offset="1" stop-color="{ru[3]}" stop-opacity=".66"/>
    </linearGradient>
    <linearGradient id="dropThread" x1="0" y1="78" x2="0" y2="730" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{t['gold_light']}" stop-opacity=".88"/>
      <stop offset=".22" stop-color="{t['celadon']}" stop-opacity=".56"/>
      <stop offset=".48" stop-color="{t['gold']}" stop-opacity=".18"/>
      <stop offset=".76" stop-color="{t['celadon']}" stop-opacity=".58"/>
      <stop offset="1" stop-color="{t['gold_light']}" stop-opacity=".92"/>
    </linearGradient>
    <linearGradient id="plumbFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{t['gold']}" stop-opacity=".72"/>
      <stop offset=".72" stop-color="{t['gold']}" stop-opacity=".40"/>
      <stop offset="1" stop-color="{t['gold']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="cityFade" x1="0" y1="720" x2="0" y2="844" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="white" stop-opacity="1"/>
      <stop offset=".74" stop-color="white" stop-opacity=".92"/>
      <stop offset="1" stop-color="white" stop-opacity="0"/>
    </linearGradient>
    <mask id="cityMist"><rect x="1470" y="700" width="140" height="150" fill="url(#cityFade)"/></mask>
    <radialGradient id="trArcFade" cx="1600" cy="24" r="280" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="white" stop-opacity="1"/>
      <stop offset=".68" stop-color="white" stop-opacity=".78"/>
      <stop offset="1" stop-color="white" stop-opacity="0"/>
    </radialGradient>
    <mask id="trSafe"><rect x="1310" y="0" width="290" height="220" fill="url(#trArcFade)"/></mask>
    """

    parts: list[str] = []

    # 1. 左上书卷星标与克制悬垂星锤（严守左上安全留白，绝不侵入正文区）
    parts.append(f'<path d="M42 36 Q180 29 332 36 Q180 31.5 42 37.2 Z" fill="{t["gold"]}" opacity="{f(0.42 if t["light"] else 0.34)}"/>')
    parts.append(f'<path d="M56 40 Q124 37 182 40" stroke="{t["celadon"]}" stroke-width="0.58" opacity="{f(0.36 if t["light"] else 0.26)}"/>')
    parts.append(f'<circle cx="42" cy="36" r="10.5" fill="{t["bg_deep"]}" stroke="{t["gold"]}" stroke-width="0.92" opacity=".86"/>')
    parts.append(f'<circle cx="42" cy="36" r="6.5" stroke="{t["celadon"]}" stroke-width="0.58" opacity=".58"/>')
    parts.append(star4(42, 36, 4.8, 3.0, t["gold_light"], 0.94))
    parts.append('<path d="M42 46.5 V126" stroke="url(#plumbFade)" stroke-width="0.82"/>')
    for tick_y in (64, 78, 92, 106):
        tl = 5.0 if tick_y == 92 else 2.6
        parts.append(f'<path d="M42 {tick_y} h{tl}" stroke="{t["gold"]}" stroke-width="0.65" opacity=".48"/>')
    parts.append(f'<path d="M42 121 Q44 127 46.5 129 Q44 131 42 139 Q40 131 37.5 129 Q40 127 42 121 Z" fill="{t["lacquer_n"]}" stroke="{t["gold"]}" stroke-width="0.86"/>')
    parts.append(f'<path d="M42 121 Q44 127 46.5 129 L42 131 Z" fill="{t["gold_matte"]}" opacity=".82"/>')

    # 2. 右上安全天角（x >= 1330, y <= 165）：明暗渐隐星盘环 + 有聚有散的收锋矿彩极光丝 + 实体分面金梭
    tr_arcs: list[str] = []
    cx, cy = 1648.0, 14.0
    for r, col, sw, op, dash in [
        (256, t["gold"], 0.72, 0.34, ""),
        (234, t["gold"], 0.94, 0.56, ""),
        (218, t["gold"], 0.62, 0.36, ""),
        (194, t["celadon"], 0.62, 0.38, "4 5"),
        (146, t["gold"], 0.80, 0.48, ""),
    ]:
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        tr_arcs.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{r}" stroke="{col}" stroke-width="{sw}" opacity="{op}"{extra}/>')

    for deg in range(122, 184, 3):
        rad = math.radians(deg)
        r0 = 234.0
        length = 11.0 if deg % 12 == 0 else (6.0 if deg % 6 == 0 else 3.2)
        x0, y0 = cx + r0 * math.cos(rad), cy + r0 * math.sin(rad)
        x1, y1 = cx + (r0 - length) * math.cos(rad), cy + (r0 - length) * math.sin(rad)
        op = 0.66 if deg % 12 == 0 else (0.38 if deg % 6 == 0 else 0.22)
        tr_arcs.append(f'<path d="M{f(x0)} {f(y0)} L{f(x1)} {f(y1)}" stroke="{t["gold"]}" stroke-width="0.72" opacity="{op}"/>')
    parts.append(f'<g mask="url(#trSafe)">{"".join(tr_arcs)}</g>')

    # 后层极光矿彩薄晕（无硬外框，左端自然渐隐收锋）
    parts.append(
        '<path d="M1356 26 C1424 32 1476 62 1534 56 C1566 52 1584 74 1600 102 '
        'V128 C1578 98 1554 76 1518 80 C1462 86 1414 48 1356 26 Z" '
        f'fill="url(#ribbonUnder)" opacity="{f(0.76 if t["light"] else 0.72)}"/>'
    )
    # 主层极光绸带（左端于 x=1336 轻盈收锋，右侧止于 y=156，绝不触碰标题和正文顶栏）
    parts.append(
        '<path d="M1336 42 C1408 38 1468 78 1536 66 C1566 60 1586 92 1600 132 '
        'V158 C1580 116 1554 88 1520 92 C1456 100 1404 56 1336 42 Z" '
        f'fill="url(#ribbonMain)" opacity="{f(0.86 if t["light"] else 0.88)}"/>'
    )
    # 密笔有聚有散：三簇变宽收锋光丝（上密心 2 笔 + 中留一道空气缺口 + 下松边 2 笔）
    for dy_mid, w_mid, col, op in (
        (2.0, 2.2, t["ribbon_rim"], 0.88),
        (5.5, 1.3, t["ribbon_thread"], 0.68),
        (16.0, 1.8, t["ribbon_thread_gold"], 0.62),
        (21.5, 1.0, t["ribbon_thread"], 0.44),
    ):
        parts.append(
            f'<path d="M1344 43 C1412 {f(41 + dy_mid * 0.55)} 1472 {f(76 + dy_mid * 0.75)} 1534 {f(67 + dy_mid * 0.9)} '
            f'C1564 {f(63 + dy_mid)} 1584 {f(92 + dy_mid * 1.05)} 1600 {f(130 + dy_mid * 1.15)} '
            f'C1584 {f(92 + dy_mid * 1.05 + w_mid)} 1564 {f(63 + dy_mid + w_mid)} 1534 {f(67 + dy_mid * 0.9 + w_mid)} '
            f'C1472 {f(76 + dy_mid * 0.75 + w_mid * 0.7)} 1412 {f(41 + dy_mid * 0.55 + w_mid * 0.35)} 1344 43 Z" '
            f'fill="{col}" opacity="{f(op)}"/>'
        )

    # 右缘极细垂丝（严格锁在 x=1544..1582 右页边沟槽，中段有明有灭呼吸渐轻）
    spire_tip_x, spire_tip_y = 1564.0, 728.0
    parts.append(
        f'<path d="M1534 72 C1562 210 1582 350 1568 498 C1558 594 1560 662 {f(spire_tip_x)} {f(spire_tip_y)}" '
        'stroke="url(#dropThread)" stroke-width="0.90"/>'
    )
    parts.append(
        f'<path d="M1538 86 C1564 190 1580 278 1572 362" stroke="{t["celadon"]}" stroke-width="0.54" opacity=".42"/>'
    )
    parts.append(
        f'<path d="M1570 558 C1564 622 1564 674 {f(spire_tip_x + 1.5)} {f(spire_tip_y - 4)}" stroke="{t["gold"]}" stroke-width="0.58" opacity=".52"/>'
    )
    for tt in (0.12, 0.24, 0.76, 0.88, 0.95):
        px = min(1584.0, 1534 + 34 * math.sin(tt * math.pi) + 30 * tt)
        py = 72 + (spire_tip_y - 72) * tt
        col = t["gold_light"] if tt > 0.70 else t["celadon"]
        parts.append(f'<circle cx="{f(px + rng.uniform(-4, 4))}" cy="{f(py)}" r="1.05" fill="{col}" opacity=".76"/>')
    parts.append(star4(1568, 492, 3.8, 2.2, t["celadon"], 0.68))

    # 实体分面天穹金梭（紧凑置于右上安全天角 1534,72）
    sx, sy = 1534.0, 72.0
    parts.append(f'<path d="M1534 72 L1586 30 L1575 56 Z" fill="{t["shuttle_dark"]}" stroke="{t["gold"]}" stroke-width="1.10"/>')
    parts.append(f'<path d="M1534 72 L1586 30 L1562 60 Z" fill="{t["shuttle_gold"]}" stroke="{t["gold_light"]}" stroke-width="0.55"/>')
    parts.append(f'<path d="M1544 64 L1578 37" stroke="{t["ribbon_thread"]}" stroke-width="0.68" opacity=".86"/>')
    parts.append(star4(sx, sy, 12.5, 6.8, t["shuttle_star"], 0.96))
    parts.append(star4(sx, sy, 4.6, 4.6, "#ffffff", 0.96))
    for _ in range(18):
        px = rng.gauss(sx - 16, 42)
        py = rng.gauss(sy + 14, 24)
        if 1368 < px < 1592 and 24 < py < 154:
            rr = rng.uniform(0.55, 1.15)
            col = rng.choice([t["gold_light"], t["gold"], t["celadon"]])
            parts.append(f'<circle cx="{f(px)}" cy="{f(py)}" r="{f(rr)}" fill="{col}" opacity="{f(rng.uniform(0.42, 0.82))}"/>')

    # 3. 右下卷尾星城（严守 x=1500..1600, y=724..836，底部雾化渐隐，100% 避让页码和翻页控件！）
    city: list[str] = [
        f'<path d="M1496 838 L1528 806 L1546 814 L1584 748 L1600 762 V844 H1492 Z" '
        f'fill="{t["city_mtn_fill"]}" stroke="{t["gold"]}" stroke-width="0.72" opacity=".84"/>',
        f'<path d="M1584 748 L1562 790 L1578 775 L1587 788 L1598 768 Z" fill="{t["peach"]}" opacity="{f(0.58 if t["light"] else 0.50)}"/>',
        f'<path d="M1584 748 L1587 788 L1600 808 V762 Z" fill="{t["plum"]}" opacity="{f(0.44 if t["light"] else 0.46)}"/>',
    ]
    # 两座微缩星拱（仅占 x=1512..1600，绝不延伸到 x<1500 压页码）
    for i in range(2):
        ax = 1514 + i * 42
        ay = 840
        h = 34 + i * 10
        top_y = ay - h
        fill_col = "none" if i == 0 else t["city_arch_fill"]
        op_stroke = 0.44 + i * 0.24
        city.append(
            f'<path d="M{ax} {ay} V{top_y} H{ax + 42} V{ay} H{ax + 37} V{top_y + 18} '
            f'C{ax + 37} {top_y + 5} {ax + 5} {top_y + 5} {ax + 5} {top_y + 18} V{ay} Z" '
            f'fill="{fill_col}" stroke="{t["gold"]}" stroke-width="0.72" opacity="{f(op_stroke)}"/>'
        )
    # 三座微缩星城尖塔（左侧线稿 → 右侧实体被垂丝点亮）
    for idx_t, (tx, th, tw) in enumerate(((1538, 34, 11), (1558, 52, 13), (1577, 40, 12))):
        base_y = 810
        ty = base_y - th
        tip = ty - tw * 0.92
        body_fill = "none" if idx_t == 0 else t["city_spire_fill"]
        city.append(
            f'<path d="M{tx} {base_y} V{ty} L{f(tx + tw * 0.5)} {f(tip)} L{tx + tw} {ty} V{base_y} Z" '
            f'fill="{body_fill}" stroke="{t["gold"]}" stroke-width="0.76" opacity="{f(0.56 if idx_t == 0 else 0.88)}"/>'
        )
        if idx_t >= 1:
            city.append(
                f'<path d="M{tx} {ty} L{f(tx + tw * 0.5)} {f(tip)} L{f(tx + tw * 0.36)} {ty} V{base_y} H{tx} Z" '
                f'fill="{t["plum_deep"]}" opacity="{f(0.46 if t["light"] else 0.72)}"/>'
            )
            city.append(f'<path d="M{f(tx + tw * 0.5)} {f(tip)} L{tx + tw} {ty}" stroke="{t["peach"]}" stroke-width="0.82" opacity=".82"/>')
            city.append(f'<path d="M{tx + 4} {ty + 7} v4 M{tx + 8} {ty + 15} v4" stroke="{t["city_window"]}" stroke-width="1.05" opacity=".90"/>')
        if idx_t == 1:
            city.append(f'<path d="M{f(tx + tw * 0.5)} {f(tip)} V728 l7 2.5 -7 1.2" fill="{t["gold_light"]}" stroke="{t["gold_light"]}" stroke-width="0.70"/>')
            city.append(star4(spire_tip_x, spire_tip_y, 6.6, 4.0, t["gold_light"], 0.96))
            city.append(star4(spire_tip_x, spire_tip_y, 2.8, 2.8, "#ffffff", 0.96))
            city.append(f'<path d="M1560 806 C1556 822 1550 834 1544 844 H1556 C1560 832 1564 820 1568 806 Z" fill="{t["celadon_deep"]}" opacity="{f(0.46 if t["light"] else 0.38)}"/>')
    parts.append(f'<g mask="url(#cityMist)">{"".join(city)}</g>')

    # 4. 四周边框安全外沿极轻微星尘（严守内容区和页脚净空）
    for _ in range(52):
        x = rng.uniform(18, 1582)
        y = rng.uniform(16, 878)
        if 70 < x < 1522 and 78 < y < 832:
            continue
        if y > 828 and 80 < x < 1530:
            continue
        rr = rng.uniform(0.45, 0.96)
        col = rng.choice([t["gold_light"], t["gold"], t["celadon"], t["dust_neutral"]])
        op = rng.uniform(0.24, 0.62)
        parts.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rr)}" fill="{col}" opacity="{f(op)}"/>')

    save_svg(t, "atlas.svg", 1600, 900, defs, "".join(parts), par="xMidYMid slice")


def build_spindle_and_threads(t: dict) -> None:
    """双态星野织梭（spindle.svg）与双级织丝（thread.svg / thread-sub.svg）：零气刷、两端收锋汇尖！"""
    sg = t["spindle_grad"]
    ss = t["spindle_sub"]
    tg = t["thread_grad"]

    # 1. spindle.svg (600x600)：目录页右侧星盘织梭，所有笔触收束在 [36..564] 内自然收锋
    sp_defs = f"""
    <linearGradient id="spSilkA" x1="70" y1="530" x2="465" y2="54" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{sg[0]}" stop-opacity="0"/>
      <stop offset=".16" stop-color="{sg[0]}" stop-opacity=".86"/>
      <stop offset=".48" stop-color="{sg[1]}" stop-opacity=".92"/>
      <stop offset=".78" stop-color="{sg[2]}" stop-opacity=".84"/>
      <stop offset="1" stop-color="{sg[3]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="spSilkB" x1="78" y1="210" x2="536" y2="412" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{ss[0]}" stop-opacity="0"/>
      <stop offset=".22" stop-color="{ss[1]}" stop-opacity=".76"/>
      <stop offset=".72" stop-color="{ss[2]}" stop-opacity=".82"/>
      <stop offset="1" stop-color="{ss[2]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="spShuttle" x1="296" y1="286" x2="432" y2="152" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{sg[1]}"/>
      <stop offset=".55" stop-color="{sg[2]}"/>
      <stop offset="1" stop-color="{t['gold_light']}"/>
    </linearGradient>
    """
    cx, cy = 300.0, 286.0
    sp: list[str] = [
        # 受光有明有灭的偏心星盘断弧（绝非死板整圆）
        f'<path d="M108 184 A218 218 0 0 1 464 140" stroke="{t["gold"]}" stroke-width="1.05" opacity=".76"/>',
        f'<path d="M498 378 A218 218 0 0 1 182 470" stroke="{t["celadon"]}" stroke-width="0.86" opacity=".52"/>',
        f'<path d="M148 212 A168 168 0 0 1 430 180" stroke="{t["gold"]}" stroke-width="0.82" opacity=".58"/>',
        f'<path d="M454 348 A168 168 0 0 1 206 426" stroke="{t["gold"]}" stroke-width="0.72" stroke-dasharray="4 6" opacity=".42"/>',
        f'<circle cx="{f(cx)}" cy="{f(cy)}" r="126" stroke="{t["celadon"]}" stroke-width="0.65" stroke-dasharray="2 7" opacity=".40"/>',
    ]
    # 仅在受光象限刻精密分度（-146° 到 -34°）
    for deg in range(-146, -32, 3):
        rad = math.radians(deg)
        r0 = 218.0
        tl = 14.0 if deg % 15 == 0 else (7.5 if deg % 6 == 0 else 3.5)
        x0, y0 = cx + r0 * math.cos(rad), cy + r0 * math.sin(rad)
        x1, y1 = cx + (r0 - tl) * math.cos(rad), cy + (r0 - tl) * math.sin(rad)
        op = 0.78 if deg % 15 == 0 else (0.46 if deg % 6 == 0 else 0.24)
        sp.append(f'<path d="M{f(x0)} {f(y0)} L{f(x1)} {f(y1)}" stroke="{t["gold"]}" stroke-width="0.82" opacity="{op}"/>')

    # 密笔聚散 S 形收锋织丝簇：主簇（紧密 7 笔）+ 空气缺口 + 副簇（舒展 4 笔），两头全收成尖锋绝不平头！
    for k in (-3, -2, -1, 0, 1, 2, 3, 5.5, 7.0, 8.5):
        off = k * 4.4
        sw = 1.65 if k == 0 else (1.10 if abs(k) <= 2 else 0.78)
        op = 0.86 if k == 0 else (0.64 if abs(k) <= 3 else 0.44)
        sp.append(
            f'<path d="M{f(68 + off * 0.55)} {f(534 - off * 0.22)} '
            f'C{f(410 + off * 0.8)} {f(468 - off * 1.1)} {f(205 + off * 0.6)} {f(356 + off * 0.35)} {f(cx)} {f(cy)} '
            f'C{f(392 - off * 0.55)} {f(216 - off * 0.45)} {f(462 - off * 0.6)} {f(142 - off * 0.5)} {f(392 + off * 0.9)} {f(48 + abs(off) * 0.25)}" '
            f'stroke="url(#spSilkA)" stroke-width="{f(sw)}" stroke-linecap="round" opacity="{f(op)}"/>'
        )
    # 辅助横穿金丝（同样两端在边界内自然淡出收尖）
    for k in (-2, -1, 0, 1, 2):
        off = k * 5.2
        sp.append(
            f'<path d="M{f(68 + abs(off))} {f(214 + off)} Q{f(198)} {f(306 + off * 0.6)} {f(cx)} {f(cy)} '
            f'T{f(532 - abs(off))} {f(386 + off * 1.15)}" '
            f'stroke="url(#spSilkB)" stroke-width="{f(1.25 if k == 0 else 0.82)}" stroke-linecap="round" opacity="{f(0.76 if k == 0 else 0.46)}"/>'
        )

    # 实体分面矿彩金梭（亮色青金石钴蓝 + 孔雀青 + 赤铜金，零死黑）
    sp.extend([
        f'<path d="M300 286 Q332 212 436 148 Q378 260 300 286 Z" fill="{t["shuttle_dark"]}" stroke="{t["gold_light"]}" stroke-width="1.15"/>',
        f'<path d="M300 286 L436 148 Q378 260 300 286 Z" fill="url(#spShuttle)" opacity=".88"/>',
        f'<path d="M314 272 L422 162" stroke="{t["ribbon_thread"]}" stroke-width="0.90" opacity=".88"/>',
        star4(cx, cy, 24.0, 13.0, t["gold_light"], 0.98),
        star4(cx, cy, 9.0, 9.0, t["star_core"] if t["light"] else "#ffffff", 0.95),
        star4(114, 214, 8.5, 4.8, t["gold"], 0.88),
        star4(472, 286, 10.5, 6.0, t["celadon"], 0.92),
        star4(406, 86, 6.5, 3.8, t["gold_light"], 0.86),
    ])
    rng_sp = random.Random(2026)
    for _ in range(28):
        ang = rng_sp.uniform(0, math.tau)
        rad = rng_sp.uniform(76, 232)
        px = cx + rad * math.cos(ang)
        py = cy + rad * math.sin(ang)
        rr = rng_sp.uniform(0.9, 2.0)
        col = rng_sp.choice([t["gold"], t["gold_light"], t["celadon"]])
        if rr > 1.7:
            sp.append(star4(px, py, rr * 2.8, rr * 1.6, col, 0.84))
        else:
            sp.append(f'<circle cx="{f(px)}" cy="{f(py)}" r="{f(rr)}" fill="{col}" opacity="{f(rng_sp.uniform(0.45, 0.84))}"/>')
    save_svg(t, "spindle.svg", 600, 600, sp_defs, "".join(sp), par="xMidYMid meet")

    # 2. thread.svg (560x56)：主收锋织丝（聚焦页顶饰），两端收尖渐隐，零马卡龙粉
    th_defs = f"""
    <linearGradient id="thMain" x1="18" y1="28" x2="542" y2="28" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{tg[0]}" stop-opacity="0"/>
      <stop offset=".16" stop-color="{tg[0]}" stop-opacity=".86"/>
      <stop offset=".42" stop-color="{tg[1]}" stop-opacity=".95"/>
      <stop offset=".68" stop-color="{tg[2]}" stop-opacity=".90"/>
      <stop offset=".86" stop-color="{tg[3]}" stop-opacity=".82"/>
      <stop offset="1" stop-color="{tg[3]}" stop-opacity="0"/>
    </linearGradient>
    """
    th: list[str] = [
        f'<path d="M18 28 Q154 14 280 28 Q406 42 542 28 Q406 39 280 26.5 Q154 17 18 28 Z" fill="url(#thMain)" opacity=".90"/>',
    ]
    for idx_s, amp in enumerate((-10.0, -5.5, 4.5, 9.0)):
        op = 0.72 if abs(amp) < 6 else 0.42
        sw = 1.05 if abs(amp) < 6 else 0.72
        th.append(
            f'<path d="M{26 + abs(amp) * 1.6} 28 Q154 {f(28 + amp)} 280 28 T{534 - abs(amp) * 1.6} 28" '
            f'stroke="url(#thMain)" stroke-width="{f(sw)}" stroke-linecap="round" opacity="{f(op)}"/>'
        )
    th.extend([
        f'<path d="M280 12 Q284.5 23 295 28 Q284.5 33 280 44 Q275.5 33 265 28 Q275.5 23 280 12 Z" fill="{t["bg_deep"]}" stroke="{t["gold_light"]}" stroke-width="1.10"/>',
        star4(280, 28, 12.0, 6.8, t["gold_light"] if not t["light"] else t["gold_matte"], 0.98),
        f'<circle cx="280" cy="28" r="2.2" fill="{t["star_core"] if t["light"] else "#ffffff"}"/>',
        star4(174, 24, 4.2, 2.5, t["celadon"], 0.86),
        star4(386, 32, 4.2, 2.5, t["gold"], 0.86),
    ])
    save_svg(t, "thread.svg", 560, 56, th_defs, "".join(th), par="xMidYMid meet")

    # 3. thread-sub.svg (480x36)：次级收锋静丝（聚焦页底饰 + 尾页牌记），克制呼应不重复
    ts_defs = f"""
    <linearGradient id="thSub" x1="22" y1="18" x2="458" y2="18" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{t['gold']}" stop-opacity="0"/>
      <stop offset=".24" stop-color="{t['gold']}" stop-opacity=".82"/>
      <stop offset=".50" stop-color="{t['celadon']}" stop-opacity=".92"/>
      <stop offset=".76" stop-color="{t['gold']}" stop-opacity=".82"/>
      <stop offset="1" stop-color="{t['gold']}" stop-opacity="0"/>
    </linearGradient>
    """
    ts = [
        '<path d="M22 18 Q138 12.5 240 18 Q342 23.5 458 18 Q342 21.5 240 16.8 Q138 14.5 22 18 Z" fill="url(#thSub)" opacity=".88"/>',
        '<path d="M68 18 Q154 24 240 18 T412 18" stroke="url(#thSub)" stroke-width="0.82" stroke-linecap="round" opacity=".62"/>',
        f'<path d="M240 7 Q243.5 14.5 251 18 Q243.5 21.5 240 29 Q236.5 21.5 229 18 Q236.5 14.5 240 7 Z" fill="{t["bg_deep"]}" stroke="{t["gold"]}" stroke-width="1.0"/>',
        star4(240, 18, 5.2, 3.2, t["celadon"], 0.96),
    ]
    save_svg(t, "thread-sub.svg", 480, 36, ts_defs, "".join(ts), par="xMidYMid meet")


def build_h2_ruler(t: dict) -> None:
    """卷首题铭下方的微拱变宽书法星规尺（1440x24）。"""
    parts = [
        f'<path d="M0 12 Q8 10 11 4 Q14 10 22 12 Q14 14 11 20 Q8 14 0 12 Z" fill="{t["bg_deep"]}" stroke="{t["gold_light"]}" stroke-width="0.98"/>',
        star4(11, 12, 4.4, 2.8, t["gold_light"], 0.96),
        f'<path d="M21 12.2 Q260 7.6 580 11.4 Q860 12.6 1160 12.2 Q860 13.2 580 12.3 Q260 9.4 21 13.6 Z" fill="{t["gold"]}" opacity=".86"/>',
        f'<path d="M36 12.8 Q154 4.2 292 10.6 Q154 6.2 36 12.8 Z" fill="{t["celadon"]}" opacity=".68"/>',
        f'<path d="M326 11.2 Q430 15.8 548 11.8" stroke="{t["celadon_light"]}" stroke-width="0.68" opacity=".56"/>',
        star4(292, 10.6, 4.4, 2.6, t["gold_light"], 0.94),
    ]
    for i in range(1, 24):
        ti = i / 24.0
        x = 30 + ti * 360
        y = 12.5 - 2.6 * math.sin(ti * math.pi * 0.85)
        h = 5.4 if i % 5 == 0 else 2.6
        op = 0.70 if i % 5 == 0 else 0.34
        col = t["gold"] if i <= 14 else t["celadon"]
        parts.append(f'<path d="M{f(x)} {f(y - h)} L{f(x + 0.9)} {f(y)}" stroke="{col}" stroke-width="0.72" opacity="{op}"/>')
    save_svg(t, "h2-ruler.svg", 1440, 24, "", "".join(parts), par="xMinYMid slice")


def build_orbit_pendants(t: dict) -> None:
    """四步流程：简练渐隐微拱星轨 + 留足月相呼吸距的微内凹星牌（○ ◐ ◕ ●）。"""
    rp_defs = f"""
    <linearGradient id="orbG" x1="34" y1="0" x2="1406" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{t['celadon']}" stop-opacity="0"/>
      <stop offset=".12" stop-color="{t['celadon']}" stop-opacity=".68"/>
      <stop offset=".50" stop-color="{t['gold']}" stop-opacity=".80"/>
      <stop offset=".88" stop-color="{t['gold_light']}" stop-opacity=".86"/>
      <stop offset="1" stop-color="{t['gold_light']}" stop-opacity="0"/>
    </linearGradient>
    """
    rp = [
        '<path d="M34 28 Q720 15 1406 28 Q720 17.2 34 29.0 Z" fill="url(#orbG)"/>',
        f'<path d="M180 25 Q460 17 720 20" stroke="{t["celadon"]}" stroke-width="0.62" stroke-dasharray="3 6" opacity=".46"/>',
        f'<path d="M740 20 Q1040 13 1300 25" stroke="{t["gold_light"]}" stroke-width="0.72" opacity=".54"/>',
    ]
    for ti, col in ((0.25, t["celadon"]), (0.50, t["gold_light"]), (0.75, t["peach"])):
        x = 34 + ti * 1372
        y = (1 - ti) ** 2 * 28 + 2 * (1 - ti) * ti * 16.0 + ti ** 2 * 28
        rp.append(star4(x, y, 4.8, 2.8, col, 0.90))
    save_svg(t, "orbit-rail.svg", 1440, 48, rp_defs, "".join(rp), par="none")

    def lunar_disc(phase: int, mx: float, my: float, r: float = 5.6) -> str:
        s = [
            f'<path d="M{f(mx - 14)} {f(my + 2.0)} Q{f(mx)} {f(my - 3.8)} {f(mx + 14)} {f(my + 2.0)}" stroke="{t["gold"]}" stroke-width="0.54" stroke-dasharray="1.5 2.5" opacity=".54"/>',
            f'<circle cx="{f(mx)}" cy="{f(my)}" r="{f(r)}" fill="{t["moon_bg"]}" stroke="{t["moon_ring"]}" stroke-width="1.05"/>',
        ]
        if phase == 1:
            s.append(f'<circle cx="{f(mx)}" cy="{f(my)}" r="{f(r - 2.0)}" stroke="{t["celadon"]}" stroke-width="0.74" opacity=".82"/>')
        elif phase == 2:
            s.append(f'<path d="M{f(mx)} {f(my - r + 0.5)} A{f(r - 0.5)} {f(r - 0.5)} 0 0 1 {f(mx)} {f(my + r - 0.5)} Z" fill="{t["gold_matte"]}"/>')
        elif phase == 3:
            s.append(f'<circle cx="{f(mx)}" cy="{f(my)}" r="{f(r - 0.5)}" fill="{t["gold_matte"]}"/>')
            s.append(f'<path d="M{f(mx - 1.5)} {f(my - r + 0.5)} A{f(r - 0.5)} {f(r - 0.5)} 0 0 0 {f(mx - 1.5)} {f(my + r - 0.5)} A3.4 {f(r - 0.5)} 0 0 1 {f(mx - 1.5)} {f(my - r + 0.5)} Z" fill="{t["moon_bg"]}"/>')
        else:
            s.append(f'<circle cx="{f(mx)}" cy="{f(my)}" r="{f(r - 0.4)}" fill="{t["gold_light"]}"/>')
            s.append(f'<circle cx="{f(mx)}" cy="{f(my)}" r="{f(r + 2.4)}" stroke="{t["gold"]}" stroke-width="0.68" opacity=".72"/>')
        return "".join(s)

    def ogive_diamond(cx: float, cy: float, rx: float, ry: float, pinch: float) -> str:
        return (
            f"M{f(cx)} {f(cy - ry)}"
            f"Q{f(cx + rx * (0.5 - pinch))} {f(cy - ry * (0.5 - pinch))} {f(cx + rx)} {f(cy)}"
            f"Q{f(cx + rx * (0.5 - pinch))} {f(cy + ry * (0.5 - pinch))} {f(cx)} {f(cy + ry)}"
            f"Q{f(cx - rx * (0.5 - pinch))} {f(cy + ry * (0.5 - pinch))} {f(cx - rx)} {f(cy)}"
            f"Q{f(cx - rx * (0.5 - pinch))} {f(cy - ry * (0.5 - pinch))} {f(cx)} {f(cy - ry)}Z"
        )

    # 拉开月相（my=8.5, r=5.6 → 底边 14.1）与星牌上尖（cy=54, ry=26.5 → 顶尖 27.5）之间的 13px 清晰垂茎！
    cx, cy = 39.0, 54.0
    for idx in (1, 2, 3, 4):
        outer_d = ogive_diamond(cx, cy, 26.0, 27.5, 0.085)
        inner_d = ogive_diamond(cx, cy, 21.8, 23.0, 0.075)
        p = [
            f'<path d="M39 14.5 V26.5" stroke="{t["gold"]}" stroke-width="0.82" opacity=".78"/>',
            lunar_disc(idx, 39.0, 8.5, 5.6),
            f'<path d="{outer_d}" stroke="{t["gold"]}" stroke-width="0.74" opacity="{f(0.42 + idx * 0.11)}"/>',
            f'<path d="{inner_d}" fill="{t["crest_fill"]}" stroke="{t["gold"] if idx >= 3 else t["celadon"]}" stroke-width="1.15"/>',
            f'<path d="M39 31 Q29 42.5 17.2 54 Q29 65.5 39 77 L32.5 54 Z" fill="{t["crest_shadow"]}" opacity=".60"/>',
        ]
        if idx >= 2:
            p.append(f'<path d="{ogive_diamond(cx, cy, 17.5, 18.8, 0.07)}" stroke="{t["celadon"]}" stroke-width="0.58" opacity=".46"/>')
        if idx >= 3:
            p.append(f'<path d="M39 31 L42.2 35 L39 38 L35.8 35 Z" fill="{t["celadon_deep"]}" stroke="{t["gold"]}" stroke-width="0.60"/>')
            p.append(f'<path d="M39 77 L42.2 73 L39 70 L35.8 73 Z" fill="{t["plum"]}" stroke="{t["gold"]}" stroke-width="0.60"/>')
            p.append(f'<path d="M7 54 H13 M65 54 H71" stroke="{t["gold"]}" stroke-width="0.84" opacity=".64"/>')
        if idx == 4:
            p.append(f'<path d="{outer_d}" stroke="{t["gold_light"]}" stroke-width="0.94" opacity=".84"/>')
            p.append(star4(39, 86.0, 4.2, 2.5, t["gold_light"], 0.94))
        else:
            p.append(f'<circle cx="39" cy="85.5" r="1.4" fill="{t["gold"]}" opacity=".70"/>')
        save_svg(t, f"crest-{idx}.svg", 78, 92, "", "".join(p))

    outer_a = ogive_diamond(cx, cy, 27.5, 28.8, 0.095)
    inner_a = ogive_diamond(cx, cy, 22.8, 24.0, 0.080)
    pa = [
        f'<path d="M39 14.5 V25.2" stroke="{t["gold_light"]}" stroke-width="1.0"/>',
        lunar_disc(4, 39.0, 8.5, 5.8),
        f'<g transform="rotate(-23.5 {cx} {cy})">'
        f'<ellipse cx="{cx}" cy="{cy}" rx="33" ry="10.0" stroke="{t["celadon"]}" stroke-width="0.72" opacity=".62"/>'
        f'</g>',
        f'<path d="M4 54 H11 M67 54 H74" stroke="{t["gold_light"]}" stroke-width="1.0"/>',
        f'<path d="{outer_a}" fill="{t["crest_active_outer"]}" stroke="{t["crest_active_gold_hi"]}" stroke-width="1.15"/>',
        f'<path d="{inner_a}" fill="{t["crest_active_inner"]}" stroke="{t["crest_active_gold"]}" stroke-width="1.15"/>',
        f'<path d="M39 30 Q49 42 61.8 54 L51 54 L39 38 Z" fill="{t["crest_active_celadon_deep"]}" opacity=".72"/>',
        f'<path d="M39 78 Q49 66 61.8 54 L51 54 L39 70 Z" fill="{t["crest_active_plum"]}" opacity=".56"/>',
        f'<path d="M39 30 L42.2 34 L39 36.8 L35.8 34 Z" fill="{t["crest_active_peach"]}" stroke="{t["crest_active_gold_hi"]}" stroke-width="0.60"/>',
        f'<path d="M39 78 L42.2 74 L39 71.2 L35.8 74 Z" fill="{t["crest_active_matte"]}" stroke="{t["crest_active_gold_hi"]}" stroke-width="0.60"/>',
        star4(39, 87.2, 4.8, 2.8, t["gold_light"], 0.96),
        star4(7, 54, 3.8, 2.4, t["celadon"], 0.90),
        star4(71, 54, 3.8, 2.4, t["celadon"], 0.90),
    ]
    save_svg(t, "crest-active.svg", 78, 92, "", "".join(pa))

    save_svg(
        t, "step-pin.svg", 168, 12, "",
        f'<path d="M16 7 Q50 4.5 74 6.5 M94 6.5 Q118 4.5 152 7" stroke="{t["gold"]}" stroke-width="0.76" opacity=".52"/>'
        f'<path d="M84 3 L88 6.5 L84 10 L80 6.5 Z" fill="{t["bg_deep"]}" stroke="{t["celadon"]}" stroke-width="0.90"/>',
    )
    save_svg(
        t, "step-pin-active.svg", 216, 14, "",
        f'<path d="M10 9 Q58 4 98 7.2 M118 7.2 Q158 4 206 9" stroke="{t["gold_light"]}" stroke-width="1.05" opacity=".88"/>'
        f'<path d="M44 9.2 Q74 6.8 96 7.8 M120 7.8 Q142 6.8 172 9.2" stroke="{t["celadon"]}" stroke-width="0.62" opacity=".62"/>'
        + star4(108, 7.2, 5.4, 3.2, t["gold_light"], 0.98),
    )


def build_cartouche_assets(t: dict) -> None:
    """漆版/宣纸图版内凹角件与星菱微标（已移除杂乱卡内流星贴片，保持内容面沉静克制）。"""
    cut = t["corner_cut"]
    for suffix, stroke_main, stroke_sub, dot_fill in (
        ("normal", t["gold"], t["celadon"], t["gold_light"]),
        ("seal", t["rose"], t["gold"], t["rose_light"]),
    ):
        tl = (
            f'<path d="M0 0 H15 A15 15 0 0 1 0 15 Z" fill="{cut}"/>'
            f'<path d="M15 0.5 H32 M0.5 15 V32" stroke="{stroke_main}" stroke-width="1.02" opacity=".84"/>'
            f'<path d="M0.5 15 A14.5 14.5 0 0 0 15 0.5" stroke="{stroke_main}" stroke-width="1.14" opacity=".92"/>'
            f'<path d="M0.5 19.5 A19 19 0 0 0 19.5 0.5" stroke="{stroke_sub}" stroke-width="0.62" opacity=".52"/>'
            + star4(6.0, 6.0, 4.0, 2.5, dot_fill, 0.92)
        )
        tr = (
            f'<path d="M17 0 H32 V15 A15 15 0 0 1 17 0 Z" fill="{cut}"/>'
            f'<path d="M0 0.5 H17 M31.5 15 V32" stroke="{stroke_main}" stroke-width="1.02" opacity=".84"/>'
            f'<path d="M17 0.5 A14.5 14.5 0 0 0 31.5 15" stroke="{stroke_main}" stroke-width="1.14" opacity=".92"/>'
            f'<path d="M12.5 0.5 A19 19 0 0 0 31.5 19.5" stroke="{stroke_sub}" stroke-width="0.62" opacity=".52"/>'
            + star4(26.0, 6.0, 4.0, 2.5, dot_fill, 0.92)
        )
        bl = (
            f'<path d="M0 17 A15 15 0 0 1 15 32 H0 Z" fill="{cut}"/>'
            f'<path d="M0.5 0 V17 M15 31.5 H32" stroke="{stroke_main}" stroke-width="0.92" opacity=".72"/>'
            f'<path d="M0.5 17 A14.5 14.5 0 0 1 15 31.5" stroke="{stroke_main}" stroke-width="1.04" opacity=".84"/>'
            f'<circle cx="6.0" cy="26.0" r="1.55" fill="{dot_fill}" opacity=".82"/>'
        )
        br = (
            f'<path d="M32 17 V32 H17 A15 15 0 0 1 32 17 Z" fill="{cut}"/>'
            f'<path d="M31.5 0 V17 M0 31.5 H17" stroke="{stroke_main}" stroke-width="0.92" opacity=".72"/>'
            f'<path d="M31.5 17 A14.5 14.5 0 0 0 17 31.5" stroke="{stroke_main}" stroke-width="1.04" opacity=".84"/>'
            f'<circle cx="26.0" cy="26.0" r="1.55" fill="{dot_fill}" opacity=".82"/>'
        )
        save_svg(t, f"c-{suffix}-tl.svg", 32, 32, "", tl)
        save_svg(t, f"c-{suffix}-tr.svg", 32, 32, "", tr)
        save_svg(t, f"c-{suffix}-bl.svg", 32, 32, "", bl)
        save_svg(t, f"c-{suffix}-br.svg", 32, 32, "", br)

    save_svg(
        t, "gem-normal.svg", 18, 18, "",
        f'<path d="M9 1 Q11.5 6.5 17 9 Q11.5 11.5 9 17 Q6.5 11.5 1 9 Q6.5 6.5 9 1 Z" fill="{t["bg_deep"]}" stroke="{t["gold_light"]}" stroke-width="1.05"/>'
        f'<circle cx="9" cy="9" r="2.7" fill="{t["celadon"]}"/>',
    )
    save_svg(
        t, "gem-seal.svg", 18, 18, "",
        f'<path d="M9 1 Q11.5 6.5 17 9 Q11.5 11.5 9 17 Q6.5 11.5 1 9 Q6.5 6.5 9 1 Z" fill="{t["lacquer_s"]}" stroke="{t["rose"]}" stroke-width="1.05"/>'
        f'<path d="M10.4 5.2 A4.0 4.0 0 1 0 10.4 12.8 A2.9 2.9 0 1 1 10.4 5.2 Z" fill="{t["rose_light"]}"/>',
    )


def build_epigram_and_micro(t: dict) -> None:
    """引文克制弯月题记、微拱星枝尺、干爽金羽列表标、页脚导丝。"""
    q_body = (
        f'<path d="M18 5 C7 10 6 26 14.5 29.5 C18.5 30.5 20.2 25.5 16 23.5 C11.8 21.5 12 12.8 18.8 7 Z" fill="{t["gold_matte"]}" stroke="{t["gold_light"]}" stroke-width="0.65" opacity=".92"/>'
        f'<path d="M31 6 C21.5 11 21 24.5 28.5 26.8 C31.8 27.6 33.2 23.2 29.8 21.8 C26.4 20.4 26.6 13.2 31.8 7.8 Z" fill="{t["gold"]}" opacity=".64"/>'
        + star4(12.5, 33, 3.2, 2.0, t["gold_light"], 0.88)
    )
    save_svg(t, "epigram-quote.svg", 44, 38, "", q_body)

    c_body = (
        f'<path d="M8 12 Q240 4.5 442 9.5 Q240 6.2 8 12 Z" fill="{t["gold"]}" opacity=".80"/>'
        f'<path d="M220 8.5 Q332 13 436 9.5" stroke="{t["celadon"]}" stroke-width="0.65" opacity=".60"/>'
        f'<path d="M442 9.5 Q448 7.5 450 3.5 Q452 7.5 458 9.5 Q452 11.5 450 15.5 Q448 11.5 442 9.5 Z" fill="{t["bg_deep"]}" stroke="{t["gold_light"]}" stroke-width="0.95"/>'
        + star4(450, 9.5, 3.4, 2.2, t["gold_light"], 0.96)
    )
    for tx, ty in ((326, 7.6), (350, 7.8), (374, 8.2), (398, 8.6), (422, 9.0)):
        c_body += f'<path d="M{tx} {f(ty - 3.6)} V{f(ty)}" stroke="{t["gold"]}" stroke-width="0.70" opacity=".62"/>'
    save_svg(t, "epigram-rule.svg", 464, 18, "", c_body, par="xMaxYMid slice")

    save_svg(
        t, "bullet.svg", 18, 18, "",
        f'<path d="M2 15 Q8 8 16 3 Q10 10 2 15 Z" fill="{t["gold_light"]}"/>'
        f'<path d="M5.5 11 Q7.5 4.8 16 3 L9.5 7.2 Z" fill="{t["gold_matte"]}"/>'
        f'<path d="M6.5 13 Q13 12 15.5 6.5 L11 10 Z" fill="{t["celadon"]}" opacity=".86"/>',
    )

    f_body = (
        f'<path d="M0 7 H158" stroke="{t["gold"]}" stroke-width="0.98" opacity=".76"/>'
        f'<path d="M90 7 Q124 2.5 156 7" stroke="{t["celadon"]}" stroke-width="0.68" opacity=".60"/>'
        f'<path d="M158 7 Q164 5.5 166 2 Q168 5.5 174 7 Q168 8.5 166 12 Q164 8.5 158 7 Z" fill="{t["bg_deep"]}" stroke="{t["gold_light"]}" stroke-width="0.98"/>'
        + star4(166, 7, 3.4, 2.2, t["gold_light"], 0.96)
    )
    save_svg(t, "footer-tip.svg", 180, 14, "", f_body, par="xMaxYMid meet")


def build_batch1_narrative_assets(t: dict) -> None:
    """第一批叙事论证组件资产（M12/M15/M17/M18/M19）。"""
    save_svg(
        t, "bullet-seal.svg", 18, 18, "",
        f'<path d="M2 15 Q8 8.5 16 3 Q10.5 10.5 2 15 Z" fill="{t["rose_light"]}"/>'
        f'<path d="M5.5 11 Q7.5 5 16 3 L9.5 7.4 Z" fill="{t["rose"]}"/>'
        f'<path d="M9.5 11.2 L13.8 7.6" stroke="{t["gold_light"]}" stroke-width="0.92" opacity=".90"/>',
    )

    hr_p = [
        f'<path d="M18 14 Q146 6.5 272 12 Q146 8.4 18 14 Z" fill="{t["gold"]}" opacity=".80"/>',
        f'<path d="M582 14 Q454 6.5 328 12 Q454 8.4 582 14 Z" fill="{t["gold"]}" opacity=".80"/>',
        f'<path d="M112 12.6 Q192 16.5 268 12.5" stroke="{t["celadon"]}" stroke-width="0.65" opacity=".58"/>',
        f'<path d="M488 12.6 Q408 16.5 332 12.5" stroke="{t["celadon"]}" stroke-width="0.65" opacity=".58"/>',
    ]
    for dx in (42, 62, 82, 102, 122):
        h = 4.2 if dx == 82 else 2.2
        hr_p.append(f'<path d="M{300 - dx} {f(10.8 - h)} V10.8" stroke="{t["gold"]}" stroke-width="0.68" opacity=".56"/>')
        hr_p.append(f'<path d="M{300 + dx} {f(10.8 - h)} V10.8" stroke="{t["gold"]}" stroke-width="0.68" opacity=".56"/>')
    hr_p.extend([
        f'<path d="M300 2 Q306 9.5 316 12 Q306 14.5 300 22 Q294 14.5 284 12 Q294 9.5 300 2 Z" fill="{t["bg_deep"]}" stroke="{t["gold_light"]}" stroke-width="0.98"/>',
        f'<path d="M301.8 7.2 A5.0 5.0 0 1 0 301.8 16.8 A3.6 3.6 0 1 1 301.8 7.2 Z" fill="{t["gold_light"]}"/>',
        star4(274, 12, 3.6, 2.2, t["celadon"], 0.90),
        star4(326, 12, 3.6, 2.2, t["celadon"], 0.90),
    ])
    save_svg(t, "hr-bridge.svg", 600, 24, "", "".join(hr_p), par="xMidYMid meet")

    tk = [
        f'<path d="M4 12 Q220 5.5 520 10.5 Q820 12.2 1140 11.4 Q820 13.0 520 11.8 Q220 7.4 4 13.4 Z" fill="{t["gold"]}" opacity=".86"/>',
        f'<path d="M18 12.8 Q128 4.2 246 9.2 Q128 6.0 18 12.8 Z" fill="{t["celadon"]}" opacity=".68"/>',
        f'<path d="M276 9.8 Q386 14.8 518 11.2" stroke="{t["celadon_light"]}" stroke-width="0.65" opacity=".54"/>',
        f'<path d="M246 9.2 Q252 7.4 254 3.4 Q256 7.4 262 9.2 Q256 11.0 254 15.0 Q252 11.0 246 9.2 Z" fill="{t["bg_deep"]}" stroke="{t["gold_light"]}" stroke-width="0.92"/>',
        star4(254, 9.2, 3.2, 2.0, t["gold_light"], 0.96),
        star4(520, 11.2, 3.2, 2.0, t["celadon"], 0.88),
        f'<circle cx="660" cy="11.6" r="1.2" fill="{t["gold_light"]}" opacity=".66"/>',
        f'<circle cx="840" cy="11.7" r="1.0" fill="{t["celadon"]}" opacity=".48"/>',
    ]
    for i in range(1, 16):
        ti = i / 16.0
        x = 18 + ti * 216
        y = 12.2 - 3.4 * math.sin(ti * math.pi * 0.9)
        h = 4.6 if i % 4 == 0 else 2.2
        tk.append(f'<path d="M{f(x)} {f(y - h)} L{f(x + 0.8)} {f(y)}" stroke="{t["gold"] if i <= 9 else t["celadon"]}" stroke-width="0.70" opacity="{f(0.66 if i % 4 == 0 else 0.34)}"/>')
    save_svg(t, "takeaway-rule.svg", 1200, 20, "", "".join(tk), par="xMinYMid slice")

    # 子午单轴（去掉紧贴的副竖线，消除目录页双线错觉）
    ca = [
        f'<path d="M12 10 V142" stroke="{t["gold"]}" stroke-width="1.06" opacity=".78"/>',
        f'<path d="M12 156 V348" stroke="{t["celadon"]}" stroke-width="0.96" opacity=".66"/>',
        f'<path d="M12 362 V506" stroke="{t["gold"]}" stroke-width="1.06" opacity=".76"/>',
        star4(12, 149, 3.6, 2.2, t["gold_light"], 0.90),
        star4(12, 355, 3.6, 2.2, t["celadon"], 0.88),
        f'<circle cx="12" cy="8" r="1.45" fill="{t["gold_light"]}" opacity=".82"/>',
        f'<circle cx="12" cy="508" r="1.45" fill="{t["gold_light"]}" opacity=".82"/>',
    ]
    for y in range(28, 496, 20):
        if abs(y - 149) < 12 or abs(y - 355) < 12:
            continue
        tl = 4.0 if y % 60 == 28 else 2.0
        col = t["gold"] if (y < 149 or y > 355) else t["celadon"]
        ca.append(f'<path d="M12 {y} h{-tl}" stroke="{col}" stroke-width="0.62" opacity="{f(0.56 if tl > 3 else 0.30)}"/>')
    save_svg(t, "chronicle-axis.svg", 24, 520, "", "".join(ca), par="xMidYMid slice")

    car = (
        f'<path d="M0 7 Q6 5.5 8 2 Q10 5.5 16 7 Q10 8.5 8 12 Q6 8.5 0 7 Z" fill="{t["bg_deep"]}" stroke="{t["gold_light"]}" stroke-width="0.92"/>'
        + star4(8, 7, 3.0, 1.9, t["gold_light"], 0.96)
        + f'<path d="M16 6.8 Q112 3.2 268 7.5 Q112 5.0 16 8.0 Z" fill="{t["gold"]}" opacity=".84"/>'
        + f'<path d="M26 7.8 Q92 11.4 176 7.0" stroke="{t["celadon"]}" stroke-width="0.65" opacity=".64"/>'
        + star4(176, 7.0, 3.2, 2.0, t["celadon"], 0.90)
    )
    save_svg(t, "chronicle-active-rule.svg", 280, 14, "", car, par="xMinYMid slice")

    da = [
        f'<path d="M46 10 L31 102" stroke="{t["celadon"]}" stroke-width="0.96" opacity=".82"/>',
        f'<path d="M25 158 L10 250" stroke="{t["rose"]}" stroke-width="0.96" opacity=".76"/>',
        f'<path d="M41.5 38 l5 1.8 M38.5 56 l3.5 1.3 M35.5 74 l5 1.8" stroke="{t["gold"]}" stroke-width="0.68" opacity=".62"/>',
        f'<path d="M20.5 186 l-5 -1.8 M17.5 204 l-3.5 -1.3 M14.5 222 l-5 -1.8" stroke="{t["rose"]}" stroke-width="0.68" opacity=".58"/>',
        f'<path d="M24 106 A24 24 0 0 0 6 126" stroke="{t["rose"]}" stroke-width="1.05" opacity=".82"/>',
        f'<path d="M6.5 135 A24 24 0 0 0 24 154" stroke="{t["rose"]}" stroke-width="0.90" stroke-dasharray="4 3.5" opacity=".68"/>',
        f'<path d="M32 106 A24 24 0 0 1 32 154" stroke="{t["gold_light"]}" stroke-width="1.15" opacity=".92"/>',
        f'<path d="M31 111 A19 19 0 0 1 31 149" stroke="{t["celadon"]}" stroke-width="0.74" opacity=".72"/>',
        f'<path d="M28 111 Q33 124 44 130 Q33 136 28 149 Q23 136 12 130 Q23 124 28 111 Z" fill="{t["crest_active_outer"]}" stroke="{t["crest_active_gold_hi"]}" stroke-width="1.05"/>',
        f'<path d="M28 114 Q32 124 40.5 130 L28 130 Z" fill="{t["crest_active_celadon_deep"]}" opacity=".82"/>',
        f'<path d="M28 146 Q32 136 40.5 130 L28 130 Z" fill="{t["crest_active_matte"]}" opacity=".70"/>',
        f'<path d="M28 114 Q24 124 15.5 130 Q24 136 28 146 Z" fill="{t["lacquer_s"] if not t["light"] else "#5c3944"}" opacity=".84"/>',
        star4(28, 130, 5.4, 3.2, t["crest_active_gold_hi"], 0.98),
        star4(46, 10, 3.4, 2.0, t["celadon"], 0.90),
        f'<circle cx="10" cy="250" r="1.6" fill="{t["rose_light"]}" opacity=".80"/>',
    ]
    save_svg(t, "diptych-axis.svg", 56, 260, "", "".join(da), par="xMidYMid meet")

    dp = [
        f'<path d="M0 9 Q4 7.5 6 4.5 Q8 7.5 12 9 Q8 10.5 6 13.5 Q4 10.5 0 9 Z" fill="{t["lacquer_s"]}" stroke="{t["rose"]}" stroke-width="0.92"/>',
        f'<path d="M12 9.2 Q94 7.6 172 9.2" stroke="{t["rose"]}" stroke-width="1.18" opacity=".86"/>',
        f'<path d="M168 13.5 L178 4.5 M176 13.5 L186 4.5" stroke="{t["gold_light"]}" stroke-width="0.86" opacity=".80"/>',
        f'<path d="M188 9.2 H328" stroke="{t["rose"]}" stroke-width="0.86" stroke-dasharray="6 6" opacity=".52"/>',
        f'<path d="M342 9.2 H446" stroke="{t["rose"]}" stroke-width="0.65" stroke-dasharray="2 8" opacity=".32"/>',
    ]
    for tx in (44, 72, 100, 128, 154):
        h = 4.2 if tx == 100 else 2.2
        dp.append(f'<path d="M{tx} {f(9.0 - h)} V9.0" stroke="{t["rose_light"]}" stroke-width="0.68" opacity=".56"/>')
    save_svg(t, "diptych-prior-rule.svg", 480, 18, "", "".join(dp), par="xMinYMid slice")

    do = [
        f'<path d="M0 9 Q5 7.2 7 3.5 Q9 7.2 14 9 Q9 10.8 7 14.5 Q5 10.8 0 9 Z" fill="{t["bg_deep"]}" stroke="{t["gold_light"]}" stroke-width="0.95"/>',
        star4(7, 9, 3.0, 1.9, t["celadon"], 0.96),
        f'<path d="M14 8.8 Q144 4.2 308 8.6 Q400 9.6 472 9.0 Q400 10.2 308 9.6 Q144 6.0 14 10.2 Z" fill="{t["gold"]}" opacity=".88"/>',
        f'<path d="M26 9.5 Q116 13.8 214 8.2" stroke="{t["celadon"]}" stroke-width="0.72" opacity=".72"/>',
        star4(214, 8.2, 4.0, 2.4, t["gold_light"], 0.96),
    ]
    for i in range(1, 12):
        x = 24 + i * 16
        y = 8.6 - 2.4 * math.sin((i / 12.0) * math.pi)
        h = 4.2 if i % 4 == 0 else 2.0
        do.append(f'<path d="M{x} {f(y - h)} V{f(y)}" stroke="{t["celadon"] if i > 6 else t["gold"]}" stroke-width="0.68" opacity=".58"/>')
    save_svg(t, "diptych-ours-rule.svg", 480, 18, "", "".join(do), par="xMinYMid slice")

    th = [
        f'<path d="M0 9 Q260 5.5 640 9.0 Q920 9.6 1160 9.0 Q920 10.2 640 9.8 Q260 7.2 0 10.2 Z" fill="{t["gold"]}" opacity=".86"/>',
        f'<path d="M14 10.6 Q116 14.2 214 9.0" stroke="{t["celadon"]}" stroke-width="0.68" opacity=".62"/>',
        f'<path d="M248 9.0 Q374 4.8 498 9.0" stroke="{t["celadon_light"]}" stroke-width="0.60" opacity=".50"/>',
        f'<path d="M214 9 Q220 7.2 222 3.2 Q224 7.2 230 9 Q224 10.8 222 14.8 Q220 10.8 214 9 Z" fill="{t["bg_deep"]}" stroke="{t["gold_light"]}" stroke-width="0.92"/>',
        star4(222, 9, 3.0, 1.9, t["gold_light"], 0.96),
        star4(498, 9, 3.2, 2.0, t["celadon"], 0.90),
        f'<circle cx="760" cy="9.2" r="1.2" fill="{t["gold_light"]}" opacity=".60"/>',
    ]
    for tx in (44, 72, 100, 128, 156, 184, 256, 286, 316, 346):
        h = 4.4 if tx in (100, 286) else 2.2
        th.append(f'<path d="M{tx} {f(8.2 - h)} V8.2" stroke="{t["gold"] if tx < 214 else t["celadon"]}" stroke-width="0.68" opacity=".58"/>')
    save_svg(t, "theorem-head.svg", 1200, 18, "", "".join(th), par="xMinYMid slice")

    tf = [
        f'<path d="M40 15 H420" stroke="{t["gold"]}" stroke-width="0.72" stroke-dasharray="4 7" opacity=".42"/>',
        f'<path d="M446 15 H682" stroke="{t["gold"]}" stroke-width="0.78" stroke-dasharray="5 5" opacity=".52"/>',
        f'<path d="M698 15 Q900 19.5 1150 14.5 Q900 17.8 698 15 Z" fill="{t["gold"]}" opacity=".82"/>',
        f'<path d="M928 16.5 Q1034 10.5 1148 14.5" stroke="{t["celadon"]}" stroke-width="0.65" opacity=".62"/>',
        f'<circle cx="690" cy="15" r="1.45" fill="{t["celadon"]}" opacity=".80"/>',
        star4(928, 16.5, 3.6, 2.2, t["gold_light"], 0.92),
        f'<circle cx="1174" cy="14" r="11.5" stroke="{t["gold"]}" stroke-width="0.78" stroke-dasharray="3 2.5" opacity=".72"/>',
        f'<path d="M1174 2.5 Q1178 10.5 1186 14 Q1178 17.5 1174 25.5 Q1170 17.5 1162 14 Q1170 10.5 1174 2.5 Z" fill="{t["bg_deep"]}" stroke="{t["gold_light"]}" stroke-width="1.05"/>',
        f'<path d="M1175.4 9.6 A4.5 4.5 0 1 0 1175.4 18.4 A3.2 3.2 0 1 1 1175.4 9.6 Z" fill="{t["gold_light"]}"/>',
        star4(1177.6, 14, 2.8, 1.8, t["celadon"], 0.96),
    ]
    save_svg(t, "theorem-foot.svg", 1200, 28, "", "".join(tf), par="xMaxYMid slice")

    tn = [
        f'<path d="M0 5 H232 M254 5 H520" stroke="{t["gold"]}" stroke-width="0.68" opacity=".52"/>',
        star4(243, 5, 3.2, 2.0, t["celadon"], 0.88),
    ]
    for tx in range(24, 224, 24):
        tn.append(f'<path d="M{tx} 2.6 V5" stroke="{t["gold"]}" stroke-width="0.60" opacity=".46"/>')
    for tx in range(272, 488, 28):
        tn.append(f'<path d="M{tx} 2.6 V5" stroke="{t["celadon"]}" stroke-width="0.60" opacity=".42"/>')
    save_svg(t, "theorem-note-rule.svg", 560, 10, "", "".join(tn), par="xMinYMid slice")


def build_batch2_instrument_assets(t: dict) -> None:
    """第二批数据、图表、代码与公式天文仪器资产（M20–M26）。"""
    save_svg(
        t, "mini-tl.svg", 18, 18, "",
        f'<path d="M9 0.6 H18 M0.6 9 V18" stroke="{t["gold"]}" stroke-width="0.98" opacity=".82"/>'
        f'<path d="M0.6 9 A8.4 8.4 0 0 0 9 0.6" stroke="{t["gold_light"]}" stroke-width="1.08" opacity=".92"/>'
        f'<circle cx="3.8" cy="3.8" r="1.25" fill="{t["celadon"]}" opacity=".86"/>',
    )
    save_svg(
        t, "mini-tr.svg", 18, 18, "",
        f'<path d="M0 0.6 H9 M17.4 9 V18" stroke="{t["gold"]}" stroke-width="0.98" opacity=".82"/>'
        f'<path d="M9 0.6 A8.4 8.4 0 0 0 17.4 9" stroke="{t["gold_light"]}" stroke-width="1.08" opacity=".92"/>'
        f'<circle cx="14.2" cy="3.8" r="1.25" fill="{t["celadon"]}" opacity=".86"/>',
    )
    save_svg(
        t, "mini-bl.svg", 18, 18, "",
        f'<path d="M0.6 0 V9 M9 17.4 H18" stroke="{t["gold"]}" stroke-width="0.92" opacity=".70"/>'
        f'<path d="M0.6 9 A8.4 8.4 0 0 1 9 17.4" stroke="{t["gold"]}" stroke-width="1.02" opacity=".82"/>'
        f'<circle cx="3.8" cy="14.2" r="1.15" fill="{t["gold_light"]}" opacity=".78"/>',
    )
    save_svg(
        t, "mini-br.svg", 18, 18, "",
        f'<path d="M17.4 0 V9 M0 17.4 H9" stroke="{t["gold"]}" stroke-width="0.92" opacity=".70"/>'
        f'<path d="M17.4 9 A8.4 8.4 0 0 0 9 17.4" stroke="{t["gold"]}" stroke-width="1.02" opacity=".82"/>'
        f'<circle cx="14.2" cy="14.2" r="1.15" fill="{t["gold_light"]}" opacity=".78"/>',
    )

    # 象限天区（撤掉紧贴纵轴标签的 r=134 残弧和亮底脏尘点，仅留克制 Pareto 引导弧与中心微星准）
    qs = [
        f'<path d="M120 308 Q540 248 996 48" stroke="{t["gold"]}" stroke-width="0.76" stroke-dasharray="6 7" opacity=".32"/>',
        f'<path d="M240 338 Q640 224 958 28" stroke="{t["celadon"]}" stroke-width="0.64" stroke-dasharray="3 8" opacity=".26"/>',
        f'<circle cx="560" cy="174" r="20" stroke="{t["gold"]}" stroke-width="0.65" opacity=".30"/>',
        f'<circle cx="560" cy="174" r="3.0" fill="{t["bg_deep"]}" stroke="{t["gold_light"]}" stroke-width="0.95"/>',
        f'<path d="M612 96 A94 94 0 0 1 649 144" stroke="{t["gold"]}" stroke-width="0.88" opacity=".46"/>',
        f'<path d="M604 108 A80 80 0 0 1 636 148" stroke="{t["celadon"]}" stroke-width="0.62" stroke-dasharray="3 4" opacity=".38"/>',
    ]
    save_svg(t, "quadrant-sky.svg", 1120, 348, "", "".join(qs), par="xMidYMid slice")

    qo = (
        f'<path d="M22.5 5.5 A12.5 12.5 0 1 0 22.5 26.5" stroke="{t["gold"]}" stroke-width="1.0" opacity=".82"/>'
        f'<path d="M25.5 10.5 A11.5 11.5 0 0 1 25.5 21.5" stroke="{t["celadon"]}" stroke-width="0.85" stroke-dasharray="2.5 2.5" opacity=".74"/>'
        f'<path d="M16 4 Q19 13 28 16 Q19 19 16 28 Q13 19 4 16 Q13 13 16 4 Z" fill="{t["crest_active_outer"]}" stroke="{t["crest_active_gold_hi"]}" stroke-width="1.05"/>'
        + star4(16, 16, 9.2, 5.2, t["crest_active_gold_hi"], 0.98)
        + f'<circle cx="16" cy="16" r="2.2" fill="{t["crest_active_celadon_hi"]}"/>'
    )
    save_svg(t, "quadrant-ours.svg", 32, 32, "", qo)

    da = [
        f'<path d="M18 29 Q130 6 242 29 Q130 9.4 18 29 Z" fill="{t["gold"]}" opacity=".86"/>',
        f'<path d="M44 27 Q90 17 118 15.5 M142 15.5 Q170 17 216 27" stroke="{t["celadon"]}" stroke-width="0.72" opacity=".64"/>',
        f'<circle cx="16" cy="29" r="1.45" fill="{t["gold_light"]}" opacity=".82"/>',
        f'<circle cx="244" cy="29" r="1.45" fill="{t["gold_light"]}" opacity=".82"/>',
        f'<path d="M130 2 Q134 11 141 14 Q134 17 130 26 Q126 17 119 14 Q126 11 130 2 Z" fill="{t["bg_deep"]}" stroke="{t["gold_light"]}" stroke-width="1.0"/>',
        star4(130, 14, 4.4, 2.6, t["gold_light"], 0.98),
        f'<circle cx="130" cy="14" r="1.2" fill="{t["celadon"]}"/>',
    ]
    for i in range(-8, 9):
        if abs(i) <= 1:
            continue
        ti = (i + 9) / 18.0
        x = 18 + ti * 224
        y = (1 - ti) ** 2 * 29 + 2 * (1 - ti) * ti * 7.5 + ti ** 2 * 29
        h = 5.0 if abs(i) in (4, 8) else 2.5
        col = t["celadon"] if abs(i) == 4 else t["gold"]
        da.append(f'<path d="M{f(x)} {f(y - h)} V{f(y)}" stroke="{col}" stroke-width="0.72" opacity="{f(0.68 if h > 4 else 0.38)}"/>')
    save_svg(t, "dial-arc.svg", 260, 34, "", "".join(da), par="xMidYMid meet")

    dw = (
        f'<path d="M8 5 Q46 2.6 71 5 Q46 6.2 8 5 Z" fill="{t["gold"]}" opacity=".78"/>'
        f'<path d="M148 5 Q110 2.6 85 5 Q110 6.2 148 5 Z" fill="{t["gold"]}" opacity=".78"/>'
        f'<path d="M34 5.8 Q56 8.6 70 5.4 M122 5.8 Q100 8.6 86 5.4" stroke="{t["celadon"]}" stroke-width="0.64" opacity=".62"/>'
        + star4(78, 5, 4.2, 2.6, t["celadon"], 0.96)
    )
    save_svg(t, "dial-wake.svg", 156, 10, "", dw, par="xMidYMid meet")

    save_svg(
        t, "vernier-silver.svg", 28, 28, "",
        f'<path d="M14 3 V25" stroke="{t["silver"]}" stroke-width="0.90" opacity=".80"/>'
        f'<path d="M14 6.5 Q16.5 11.5 21.5 14 Q16.5 16.5 14 21.5 Q11.5 16.5 6.5 14 Q11.5 11.5 14 6.5 Z" fill="{t["bg_deep"]}" stroke="{t["silver_hi"]}" stroke-width="1.08"/>'
        f'<circle cx="14" cy="14" r="2.2" fill="{t["silver_dot"]}"/>',
    )
    save_svg(
        t, "vernier-gold.svg", 30, 30, "",
        f'<path d="M20.2 1.8 L9.8 28.2" stroke="{t["gold_light"]}" stroke-width="1.0" opacity=".92"/>'
        f'<circle cx="15" cy="15" r="11.5" stroke="{t["celadon"]}" stroke-width="0.72" stroke-dasharray="4 3" opacity=".66"/>'
        f'<path d="M15 4.5 Q18 12 25.5 15 Q18 18 15 25.5 Q12 18 4.5 15 Q12 12 15 4.5 Z" fill="{t["crest_active_outer"]}" stroke="{t["crest_active_gold_hi"]}" stroke-width="1.15"/>'
        f'<path d="M15 6.5 Q17.2 12 23 15 L15 15 Z" fill="{t["crest_active_celadon_deep"]}" opacity=".85"/>'
        f'<path d="M15 23.5 Q17.2 18 23 15 L15 15 Z" fill="{t["crest_active_matte"]}" opacity=".78"/>'
        + star4(15, 15, 5.0, 3.0, t["crest_active_gold_hi"], 0.98),
    )
    save_svg(
        t, "vernier-seal.svg", 28, 28, "",
        f'<path d="M18.5 3.5 L9.5 24.5" stroke="{t["rose"]}" stroke-width="0.98" opacity=".86"/>'
        f'<path d="M14 6.8 Q16.5 11.5 21.2 14 Q16.5 16.5 14 21.2 Q11.5 16.5 6.8 14 Q11.5 11.5 14 6.8 Z" fill="{t["lacquer_s"]}" stroke="{t["rose"]}" stroke-width="1.08"/>'
        f'<path d="M15.4 10.2 A3.8 3.8 0 1 0 15.4 17.8 A2.7 2.7 0 1 1 15.4 10.2 Z" fill="{t["rose_light"]}"/>',
    )

    save_svg(
        t, "pip-silver.svg", 14, 14, "",
        f'<path d="M7 1.2 Q8.8 5.2 12.8 7 Q8.8 8.8 7 12.8 Q5.2 8.8 1.2 7 Q5.2 5.2 7 1.2 Z" fill="{t["bg_deep"]}" stroke="{t["silver_hi"]}" stroke-width="0.98"/>'
        f'<circle cx="7" cy="7" r="1.7" fill="{t["silver_dot"]}"/>',
    )

    ce = [
        f'<path d="M6 12 V368" stroke="{t["gold"]}" stroke-width="0.88" opacity=".52"/>',
        f'<path d="M9.5 52 V164 M9.5 214 V328" stroke="{t["celadon"]}" stroke-width="0.58" opacity=".38"/>',
        star4(6, 188, 3.4, 2.0, t["celadon"], 0.78),
    ]
    for y in range(28, 360, 20):
        if abs(y - 188) < 12:
            continue
        tl = 4.5 if y % 80 == 28 else 2.2
        ce.append(f'<path d="M6 {y} h{tl}" stroke="{t["gold"]}" stroke-width="0.65" opacity="{f(0.58 if tl > 3 else 0.30)}"/>')
    save_svg(t, "code-edge.svg", 18, 380, "", "".join(ce), par="xMinYMid slice")

    # 公式托匣左右定界星柱（直角折喙+中星结，绝不误读为数学圆括号！）
    ml = (
        f'<path d="M18 6 H10 L7.5 11 V42 M7.5 62 V93 L10 98 H18" stroke="{t["gold"]}" stroke-width="1.20" opacity=".88"/>'
        f'<path d="M12.5 16 V44 M12.5 60 V88" stroke="{t["celadon"]}" stroke-width="0.62" opacity=".54"/>'
        f'<circle cx="19" cy="6" r="1.35" fill="{t["gold_light"]}" opacity=".90"/>'
        f'<circle cx="19" cy="98" r="1.35" fill="{t["gold_light"]}" opacity=".90"/>'
        + star4(7.5, 52, 5.2, 3.2, t["gold_light"], 0.94)
    )
    mr = (
        f'<path d="M8 6 H16 L18.5 11 V42 M18.5 62 V93 L16 98 H8" stroke="{t["gold"]}" stroke-width="1.20" opacity=".88"/>'
        f'<path d="M13.5 16 V44 M13.5 60 V88" stroke="{t["celadon"]}" stroke-width="0.62" opacity=".54"/>'
        f'<circle cx="7" cy="6" r="1.35" fill="{t["gold_light"]}" opacity=".90"/>'
        f'<circle cx="7" cy="98" r="1.35" fill="{t["gold_light"]}" opacity=".90"/>'
        + star4(18.5, 52, 5.2, 3.2, t["gold_light"], 0.94)
    )
    save_svg(t, "math-brace-l.svg", 26, 104, "", ml, par="xMidYMid meet")
    save_svg(t, "math-brace-r.svg", 26, 104, "", mr, par="xMidYMid meet")


def build_batch3_plates_and_variants(t: dict) -> None:
    """第三批图版微件（M27–M31）与特殊版式底板（toc / focus / folio / colophon / backup）。"""
    cap = (
        f'<path d="M18 9 Q114 4.5 198 8.2 Q114 6.6 18 9 Z" fill="{t["gold"]}" opacity=".78"/>'
        f'<path d="M402 9 Q306 4.5 222 8.2 Q306 6.6 402 9 Z" fill="{t["gold"]}" opacity=".78"/>'
        f'<path d="M96 8.4 Q148 12.2 196 8.4 M324 8.4 Q272 12.2 224 8.4" stroke="{t["celadon"]}" stroke-width="0.64" opacity=".58"/>'
        f'<path d="M210 2.5 Q213 6.8 218.5 8.2 Q213 9.6 210 14 Q207 9.6 201.5 8.2 Q207 6.8 210 2.5 Z" fill="{t["bg_deep"]}" stroke="{t["gold_light"]}" stroke-width="0.92"/>'
        + star4(210, 8.2, 3.0, 1.9, t["celadon"], 0.96)
    )
    save_svg(t, "caption-rule.svg", 420, 16, "", cap, par="xMidYMid meet")

    cit = [
        f'<path d="M2 6.5 Q128 3.2 260 6.2 Q342 7.0 412 6.5 Q342 7.6 260 7.0 Q128 4.8 2 7.5 Z" fill="{t["gold"]}" opacity=".78"/>',
        f'<path d="M14 7.4 Q98 10.6 186 6.2" stroke="{t["celadon"]}" stroke-width="0.62" opacity=".58"/>',
        star4(186, 6.2, 3.2, 2.0, t["gold_light"], 0.94),
    ]
    for tx in (36, 62, 88, 114, 140, 164):
        h = 3.2 if tx == 88 else 1.8
        cit.append(f'<path d="M{tx} {f(5.4 - h)} V5.4" stroke="{t["gold"]}" stroke-width="0.64" opacity=".52"/>')
    save_svg(t, "citation-rule.svg", 420, 12, "", "".join(cit), par="xMinYMid slice")

    sf = (
        f'<path d="M5.5 11.5 A9.2 9.2 0 0 1 11.5 5.5 M22.5 16.5 A9.2 9.2 0 0 1 16.5 22.5" stroke="{t["celadon"]}" stroke-width="1.10" opacity=".86"/>'
        f'<path d="M14 1.5 Q16 11.5 26.5 14 Q16 16.5 14 26.5 Q12 16.5 1.5 14 Q12 11.5 14 1.5 Z" fill="{t["star_full_fill"]}" stroke="{t["star_full_stroke"]}" stroke-width="0.90"/>'
        + star4(14, 14, 7.6, 4.8, t["star_full_inner"], 0.98)
        + f'<circle cx="14" cy="14" r="2.1" fill="{t["star_full_core"]}"/>'
    )
    save_svg(t, "star-full.svg", 28, 28, "", sf)

    sh = (
        f'<g transform="rotate(-23.5 11 11)">'
        f'<circle cx="11" cy="11" r="7.5" fill="{t["moon_bg"]}" stroke="{t["gold"]}" stroke-width="1.20"/>'
        f'<path d="M11 3.8 A7.2 7.2 0 0 0 11 18.2 Z" fill="{t["celadon"]}"/>'
        f'<path d="M11 3.8 V18.2" stroke="{t["gold_light"]}" stroke-width="0.88"/>'
        f'</g>'
    )
    save_svg(t, "star-half.svg", 22, 22, "", sh)

    # 强化「不支持」虚环对比度（暗色/亮色均稳过 3.5:1，投影不漏看）
    sn = (
        f'<circle cx="10" cy="10" r="6.8" fill="none" stroke="{t["silver_dim"]}" stroke-width="1.55" stroke-dasharray="3.4 2.4" opacity=".92"/>'
        f'<circle cx="10" cy="10" r="1.9" fill="{t["silver_dim"]}" opacity=".84"/>'
    )
    save_svg(t, "star-none.svg", 20, 20, "", sn)

    # 演进撕裂单斜轴（撤掉纠缠的多余竖线，只留纯粹 23.5° 天球断层斜轨）
    sp = [
        f'<path d="M52 20 L37 148" stroke="{t["celadon"]}" stroke-width="1.05" opacity=".82"/>',
        f'<path d="M27 212 L12 340" stroke="{t["rose"]}" stroke-width="1.02" opacity=".76"/>',
        f'<path d="M26 154 A28 28 0 0 0 8 180 A28 28 0 0 0 26 206" stroke="{t["rose"]}" stroke-width="0.98" stroke-dasharray="4 4" opacity=".72"/>',
        f'<path d="M38 154 A28 28 0 0 1 38 206" stroke="{t["gold_light"]}" stroke-width="1.18" opacity=".94"/>',
        f'<path d="M36 160 A21 21 0 0 1 36 200" stroke="{t["celadon"]}" stroke-width="0.76" opacity=".78"/>',
        f'<path d="M32 156 Q38 173 52 180 Q38 187 32 204 Q26 187 12 180 Q26 173 32 156 Z" fill="{t["crest_active_outer"]}" stroke="{t["crest_active_gold_hi"]}" stroke-width="1.05"/>',
        f'<path d="M32 160 Q36.5 173 47 180 L32 180 Z" fill="{t["crest_active_celadon_deep"]}" opacity=".82"/>',
        f'<path d="M32 200 Q36.5 187 47 180 L32 180 Z" fill="{t["crest_active_matte"]}" opacity=".72"/>',
        f'<path d="M32 160 Q27.5 173 17 180 Q27.5 187 32 200 Z" fill="{t["lacquer_s"] if not t["light"] else "#5c3944"}" opacity=".84"/>',
        star4(32, 180, 6.4, 3.8, t["crest_active_gold_hi"], 0.98),
        star4(52, 20, 3.8, 2.3, t["celadon"], 0.92),
        f'<circle cx="12" cy="340" r="1.8" fill="{t["rose_light"]}" opacity=".80"/>',
    ]
    save_svg(t, "split-axis.svg", 64, 360, "", "".join(sp), par="xMidYMid meet")

    # 静谧底图（toc / folio / backup）：撤去横穿顶部的弧线与跨页大圆，左上为附录徽标/图版标题留纯空，右下远塔止于 y=832 之上！
    aq_defs = f"""
    <linearGradient id="aqFade" x1="0" y1="740" x2="0" y2="838" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="white" stop-opacity="1"/>
      <stop offset=".70" stop-color="white" stop-opacity=".86"/>
      <stop offset="1" stop-color="white" stop-opacity="0"/>
    </linearGradient>
    <mask id="aqMist"><rect x="1480" y="730" width="120" height="114" fill="url(#aqFade)"/></mask>
    """
    rng_q = random.Random(3048)
    aq = [
        f'<circle cx="42" cy="36" r="10.5" fill="{t["bg_deep"]}" stroke="{t["gold"]}" stroke-width="0.90" opacity=".82"/>',
        f'<circle cx="42" cy="36" r="6.5" stroke="{t["celadon"]}" stroke-width="0.56" opacity=".56"/>',
        star4(42, 36, 4.6, 2.8, t["gold_light"], 0.92),
        f'<path d="M42 46.5 V114" stroke="{t["gold"]}" stroke-width="0.74" opacity=".46"/>',
        f'<path d="M42 110 Q44 115 46.5 117 Q44 119 42 126 Q40 119 37.5 117 Q40 115 42 110 Z" fill="{t["lacquer_n"]}" stroke="{t["gold"]}" stroke-width="0.82"/>',
        '<g mask="url(#aqMist)">'
        f'<path d="M1504 836 L1546 802 L1568 814 L1600 778 V840 H1500 Z" fill="{t["quiet_mtn"]}" stroke="{t["gold"]}" stroke-width="0.66" opacity=".72"/>'
        f'<path d="M1568 818 V774 L1575 760 L1582 774 V818 Z" fill="{t["city_spire_fill"]}" stroke="{t["gold"]}" stroke-width="0.72" opacity=".82"/>'
        + star4(1575, 749, 4.8, 2.9, t["gold_light"], 0.90)
        + "</g>",
    ]
    for _ in range(38):
        x = rng_q.uniform(18, 1582)
        y = rng_q.uniform(18, 876)
        if 70 < x < 1524 and 72 < y < 832:
            continue
        if y > 828 and 80 < x < 1530:
            continue
        rr = rng_q.uniform(0.45, 0.92)
        col = rng_q.choice([t["gold_light"], t["gold"], t["celadon"]])
        aq.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rr)}" fill="{col}" opacity="{f(rng_q.uniform(0.24, 0.60))}"/>')
    save_svg(t, "atlas-quiet.svg", 1600, 900, aq_defs, "".join(aq), par="xMidYMid slice")

    # 单句聚焦页圣殿星穹：有明有灭的断弧，去掉机械 CAD 整圆
    rng_f = random.Random(7070)
    fs = [
        f'<path d="M228 242 A610 610 0 0 0 228 658" stroke="{t["gold"]}" stroke-width="0.92" opacity="{f(0.38 if t["light"] else 0.30)}"/>',
        f'<path d="M1372 242 A610 610 0 0 1 1372 658" stroke="{t["gold"]}" stroke-width="0.92" opacity="{f(0.38 if t["light"] else 0.30)}"/>',
        f'<path d="M262 276 A584 584 0 0 0 262 624" stroke="{t["celadon"]}" stroke-width="0.64" stroke-dasharray="4 7" opacity="{f(0.28 if t["light"] else 0.22)}"/>',
        f'<path d="M1338 276 A584 584 0 0 1 1338 624" stroke="{t["celadon"]}" stroke-width="0.64" stroke-dasharray="4 7" opacity="{f(0.28 if t["light"] else 0.22)}"/>',
        f'<path d="M168 726 L396 626 M1204 274 L1432 174" stroke="{t["gold"]}" stroke-width="0.70" opacity=".32"/>',
        star4(182, 450, 7.2, 4.2, t["gold_light"], 0.80),
        star4(1418, 450, 7.2, 4.2, t["celadon"], 0.80),
        f'<path d="M84 450 H164 M1436 450 H1516" stroke="{t["gold"]}" stroke-width="0.72" opacity=".38"/>',
    ]
    for deg in list(range(-24, 26, 4)) + list(range(156, 206, 4)):
        rad = math.radians(deg)
        r0 = 610.0
        tl = 11.0 if deg % 12 == 0 else 5.0
        x0, y0 = 800.0 + r0 * math.cos(rad), 450.0 + r0 * math.sin(rad)
        x1, y1 = 800.0 + (r0 - tl) * math.cos(rad), 450.0 + (r0 - tl) * math.sin(rad)
        fs.append(f'<path d="M{f(x0)} {f(y0)} L{f(x1)} {f(y1)}" stroke="{t["gold"]}" stroke-width="0.76" opacity="{f(0.52 if tl > 8 else 0.26)}"/>')
    for _ in range(52):
        x = rng_f.uniform(30, 1570)
        y = rng_f.uniform(28, 840)
        if 290 < x < 1310 and 200 < y < 700:
            continue
        rr = rng_f.uniform(0.5, 1.05)
        col = rng_f.choice([t["gold_light"], t["gold"], t["celadon"]])
        fs.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rr)}" fill="{col}" opacity="{f(rng_f.uniform(0.24, 0.64))}"/>')
    save_svg(t, "focus-sky.svg", 1600, 900, "", "".join(fs), par="xMidYMid slice")

    # 致谢尾页星穹远山：中央微缩尖塔轻雾托起（严守 x=460..1140，两侧渐隐至 0 彻底避让页脚文字与图版号！）
    cs_defs = """
    <linearGradient id="colMaskX" x1="420" y1="0" x2="1180" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="white" stop-opacity="0"/>
      <stop offset=".20" stop-color="white" stop-opacity=".86"/>
      <stop offset=".50" stop-color="white" stop-opacity="1"/>
      <stop offset=".80" stop-color="white" stop-opacity=".86"/>
      <stop offset="1" stop-color="white" stop-opacity="0"/>
    </linearGradient>
    <mask id="colCenter"><rect x="400" y="720" width="800" height="180" fill="url(#colMaskX)"/></mask>
    """
    rng_c = random.Random(9090)
    cs = [
        f'<path d="M240 160 A1220 1220 0 0 1 1360 160" stroke="{t["gold"]}" stroke-width="0.74" opacity="{f(0.24 if t["light"] else 0.18)}"/>',
        f'<path d="M320 184 A1192 1192 0 0 1 1280 184" stroke="{t["celadon"]}" stroke-width="0.60" stroke-dasharray="4 7" opacity="{f(0.20 if t["light"] else 0.15)}"/>',
        '<g mask="url(#colCenter)">'
        f'<path d="M440 890 L570 848 L676 856 L800 830 L924 856 L1030 848 L1160 890 Z" fill="{t["colophon_mtn"]}" stroke="{t["gold"]}" stroke-width="0.70" opacity=".76"/>'
        f'<path d="M792 854 V808 L800 792 L808 808 V854 Z" fill="{t["city_spire_fill"]}" stroke="{t["gold_light"]}" stroke-width="0.80" opacity=".88"/>'
        f'<path d="M800 792 L808 808 L802 808 Z" fill="{t["peach"]}" opacity=".78"/>'
        f'<path d="M768 860 V826 L774 814 L780 826 V860 Z M820 860 V826 L826 814 L832 826 V860 Z" fill="{t["city_spire_fill"]}" stroke="{t["gold"]}" stroke-width="0.68" opacity=".72"/>'
        + star4(800, 778, 5.8, 3.4, t["gold_light"], 0.94)
        + f'<path d="M620 852 Q800 840 980 852" stroke="{t["celadon"]}" stroke-width="0.62" opacity=".46"/>'
        + "</g>",
    ]
    for _ in range(56):
        x = rng_c.uniform(28, 1572)
        y = rng_c.uniform(24, 830)
        if 240 < x < 1360 and 120 < y < 740:
            continue
        rr = rng_c.uniform(0.48, 1.05)
        col = rng_c.choice([t["gold_light"], t["gold"], t["celadon"]])
        cs.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rr)}" fill="{col}" opacity="{f(rng_c.uniform(0.24, 0.64))}"/>')
    save_svg(t, "colophon-sky.svg", 1600, 900, cs_defs, "".join(cs), par="xMidYMid slice")


def main() -> None:
    for pattern in ("v-*.svg", "vl-*.svg"):
        for old in OUT_DIR.glob(pattern):
            old.unlink()
    build_light_scenes()
    for theme in (DARK, LIGHT):
        build_atlas_canvas(theme)
        build_spindle_and_threads(theme)
        build_h2_ruler(theme)
        build_orbit_pendants(theme)
        build_cartouche_assets(theme)
        build_epigram_and_micro(theme)
        build_batch1_narrative_assets(theme)
        build_batch2_instrument_assets(theme)
        build_batch3_plates_and_variants(theme)
    dark_n = len(list(OUT_DIR.glob("v-*.svg")))
    light_n = len(list(OUT_DIR.glob("vl-*.svg")))
    print(f"Generated Voyage V13 dual-mode SVG assets: {dark_n} dark (v-*.svg) + {light_n} light (vl-*.svg) = {dark_n + light_n} total")


if __name__ == "__main__":
    main()
