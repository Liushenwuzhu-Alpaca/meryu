"""从共享色板与弦月原稿生成 Tern 观测窗样式，并在写入前检查引擎兼容性。"""

import base64
import math
import re
import xml.etree.ElementTree as ET
from urllib.parse import quote, unquote_to_bytes

from scripts.identity import art, badge
from workbench import surfaces


def _motif_gain(mode: str, *, dark: float, light: float) -> float:
    # 浅底细线经过遮罩与抗锯齿后更淡，只补偿图案，不影响窗格和文字。
    return light * 1.32 if mode == "light" else dark


def header_and_tokens(mode: str, spec: dict, base: str) -> str:
    v = spec["vars"]
    # 所有被 rgb(from ...) 引用的色值均保持直接十六进制，避免多层 var() 嵌套失效。
    return f'''@import "{mode}-{base}";

/* 由 scripts/build.py 生成，请勿手改。 */
:root {{
    color-scheme: {mode};
    --meryu-paper: {v["paper"]};
    --meryu-card: {v["card"]};
    --meryu-line: {v["line"]};
    --meryu-line-cool: {v["lineCool"]};
    --meryu-optic: {v["optic"]};
    --meryu-optic-ink: {v["opticInk"]};
    --meryu-optic-beam: {v["beam"]};
    --meryu-seal: {v["seal"]};
    --meryu-prism-a: {v["prismA"]};
    --meryu-prism-b: {v["prismB"]};
    --meryu-prism-hi: {v["prismHi"]};
    --meryu-vignette: {v["vignette"]};
    --meryu-shadow-tint: {v["shadowTint"]};
    --meryu-ease-snap: cubic-bezier(0.16, 1, 0.3, 1);
    --out: var(--meryu-ease-snap);
}}'''


def section_syntax_clarity(mode: str, spec: dict) -> str:
    dark = mode == "dark"
    syntax = spec["syntax"]
    # 文件查看器绕过 themes.css 原生褪色混合，文档注释与普通注释分层。
    return f'''/* 仅增强内置文件与 Glimpse 代码高亮，保留终端、笔记本与差异视图原有配色。 */
.ed-body > .ed-code {{
    --ed-fg: var(--tv-fg);
    --tk-variable: var(--omp-syntaxVariable);
    --tk-property: {syntax["property"]};
    --tk-operator: var(--omp-syntaxOperator);
    --tk-punct: var(--omp-syntaxPunctuation);
    --tk-comment: var(--omp-syntaxComment);
    --tk-doc: {spec["detail"]["documentation"]};
    --tk-keyword: var(--omp-syntaxKeyword);
    --tk-function: var(--omp-syntaxFunction);
    --tk-type: var(--omp-syntaxType);
    --tk-string: var(--omp-syntaxString);
    --tk-number: var(--omp-syntaxNumber);
    --tk-tag: {syntax["tag"]};
    --tk-macro: {syntax["builtin"]};
    --tk-escape: {syntax["regex"]};
    --tk-constant: {syntax["constant"]};
    --tk-heading: var(--meryu-line);
    --tk-link: var(--meryu-optic);
    --tk-inserted: {syntax["inserted"]};
    --tk-deleted: {syntax["deleted"]};
    --ed-sel: var(--tv-sel);
    --ed-git-mod-bg: rgb(from var(--meryu-line) r g b/{7 if dark else 5}%);
}}

.ed-body > .ed-code::selection,
.ed-body > .ed-code ::selection {{
    background-color: var(--ed-sel);
}}'''


def _gear_path(cx: float, cy: float, r_in: float, r_out: float, teeth: int, phase: float = 0.0) -> str:
    """生成精密梯形齿廓路径，供机械钟表擒纵轮与咬合副轮复用。"""
    pts = []
    step = 2.0 * math.pi / teeth
    for i in range(teeth):
        a0 = phase + i * step
        for frac, rad in ((0.0, r_in), (0.18, r_in), (0.30, r_out), (0.62, r_out), (0.74, r_in)):
            a = a0 + frac * step
            pts.append(f"{cx + rad * math.cos(a):.1f},{cy + rad * math.sin(a):.1f}")
    return "M" + "L".join(pts) + "Z"


def _horology_corner_svg(mode: str, spec: dict) -> str:
    """母题 B：终端窗口最右下角单实例——偏心机械钟表擒纵轮 × 阿基米德游丝 × 星轨游标弧。"""
    v = spec["vars"]
    line, optic = v["line"], v["optic"]
    a, b = v["prismA"], v["prismB"]
    gain = _motif_gain(mode, dark=0.28, light=0.18)

    # 偏心大圆心置于 (268, 268)，让 180°-270° 象限弧轻柔扫过右下静区
    cx, cy, r_main = 268.0, 268.0, 212.0
    ticks = []
    for deg in range(182, 270, 2):
        rad = math.radians(deg)
        length = 11.0 if deg % 10 == 0 else 4.5
        x0, y0 = cx + r_main * math.cos(rad), cy + r_main * math.sin(rad)
        x1, y1 = cx + (r_main - length) * math.cos(rad), cy + (r_main - length) * math.sin(rad)
        ticks.append(f"M{x0:.1f},{y0:.1f}L{x1:.1f},{y1:.1f}")

    cardinals = []
    for deg in (195, 225, 255):
        rad = math.radians(deg)
        px, py = cx + (r_main - 16.0) * math.cos(rad), cy + (r_main - 16.0) * math.sin(rad)
        cardinals.append(
            f'<path d="M{px:.1f},{py - 3.2:.1f}L{px + 2.6:.1f},{py:.1f}'
            f'L{px:.1f},{py + 3.2:.1f}L{px - 2.6:.1f},{py:.1f}Z" fill="{optic}" opacity=".85"/>'
        )

    # 偏心主擒纵轮（中心 186, 200，半径 52/58，24 齿）+ 内部阿基米德游丝螺旋
    gx, gy = 186.0, 200.0
    main_gear = _gear_path(gx, gy, 51.0, 57.5, 24)
    pinion = _gear_path(243.0, 149.0, 18.5, 23.0, 12, phase=0.22)
    spiral_pts = []
    for step_i in range(0, 96):
        t = step_i / 95.0
        ang = t * 2.65 * 2.0 * math.pi
        rr = 7.5 + 23.5 * t
        spiral_pts.append(f"{gx + rr * math.cos(ang):.1f},{gy + rr * math.sin(ang):.1f}")
    hairspring = "M" + "L".join(spiral_pts)

    spokes = "".join(
        f'<line x1="{gx + 8.5 * math.cos(math.radians(d)):.1f}" y1="{gy + 8.5 * math.sin(math.radians(d)):.1f}" '
        f'x2="{gx + 44.0 * math.cos(math.radians(d)):.1f}" y2="{gy + 44.0 * math.sin(math.radians(d)):.1f}"/>'
        for d in (18, 108, 198, 288)
    )
    stars = "".join(
        f'<g transform="translate({sx} {sy}) scale({sc})">'
        f'<circle r="2.2" fill="url(#hg)"/>'
        f'<path d="M0-1Q0 0 1 0Q0 0 0 1Q0 0-1 0Q0 0 0-1Z" fill="{optic}"/></g>'
        for sx, sy, sc in ((114, 150, 3.8), (150, 108, 2.8), (222, 92, 3.2))
    )
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300" viewBox="0 0 300 300">'
        '<defs>'
        f'<radialGradient id="hg"><stop stop-color="{optic}" stop-opacity=".45"/>'
        f'<stop offset="1" stop-color="{optic}" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="fade" cx="85%" cy="85%" r="78%">'
        '<stop offset="0" stop-color="#fff" stop-opacity="1"/>'
        '<stop offset=".72" stop-color="#fff" stop-opacity=".82"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        '<mask id="hm"><rect width="300" height="300" fill="url(#fade)"/></mask>'
        '</defs>'
        f'<g opacity="{gain:.3f}" mask="url(#hm)" fill="none" stroke="{line}">'
        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r_main:.0f}" stroke-width=".9"/>'
        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r_main + 1.8:.1f}" stroke="{a}" stroke-width=".7"/>'
        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r_main - 1.8:.1f}" stroke="{b}" stroke-width=".6"/>'
        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="184" stroke-dasharray="1.5 5.5" stroke-width=".7" opacity=".7"/>'
        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="136" stroke-width=".55" opacity=".45"/>'
        f'<path d="{"".join(ticks)}" stroke-width=".65" opacity=".75"/>'
        f'<path d="{main_gear}" stroke-width=".85"/>'
        f'<circle cx="{gx:.0f}" cy="{gy:.0f}" r="44.5" stroke-width=".75"/>'
        f'<circle cx="{gx:.0f}" cy="{gy:.0f}" r="36" stroke="{a}" stroke-width=".55" stroke-dasharray="2 4" opacity=".8"/>'
        f'<g stroke-width=".7" opacity=".75">{spokes}</g>'
        f'<path d="{hairspring}" stroke="{a}" stroke-width=".75" opacity=".9"/>'
        f'<circle cx="{gx:.0f}" cy="{gy:.0f}" r="6" stroke-width=".9"/>'
        f'<circle cx="{gx:.0f}" cy="{gy:.0f}" r="2.2" fill="{optic}" stroke="none"/>'
        f'<path d="{pinion}" stroke-width=".75" opacity=".85"/>'
        '<circle cx="243" cy="149" r="12" stroke-width=".65" opacity=".75"/>'
        f'<circle cx="243" cy="149" r="3" stroke="{a}" stroke-width=".8"/>'
        '<path d="M108 200H126M117 191V209M186 116V132M178 124H194" stroke-width=".6" opacity=".6"/>'
        f'<g stroke="none">{"".join(cardinals)}{stars}</g>'
        '</g></svg>'
    )
    return "data:image/svg+xml," + quote(svg, safe="/:,=")


def _prism_constellation_svg(mode: str, spec: dict) -> str:
    """母题 A：OMP 对话右上留白——28° 斜切棱镜色散射线 × 现代电路与星图混血星座图谱（绝不照搬大圆盘）。"""
    v = spec["vars"]
    dark = mode == "dark"
    line, optic = v["line"], v["optic"]
    a, b = v["prismA"], v["prismB"]
    c_hi = v["prismHi"] if dark else line
    gain = _motif_gain(mode, dark=0.48, light=0.31)

    # 7 颗星座主次星点坐标（错落在右上角留白，绝不侵入中央 880px 阅读列）
    beacons = ((468, 72, 17), (376, 134, 6))
    nodes = ((496, 36, 2.4), (424, 108, 2.8), (446, 174, 2.6), (322, 92, 2.2), (394, 218, 2.3))
    reticles = ((492, 144), (344, 168), (284, 52))

    beacon_svg = "".join(
        f'<g transform="translate({x} {y})">'
        f'<circle r="{s * 2}" fill="url(#pg)"/>'
        f'<circle r="{s * .85:.1f}" stroke="{line}" stroke-width=".9" opacity=".75"/>'
        f'<circle r="{s * 1.25:.1f}" stroke="{a}" stroke-dasharray="1 4"/>'
        f'<path d="M0 -{s:.1f}Q0 0 {s:.1f} 0Q0 0 0 {s:.1f}Q0 0 -{s:.1f} 0Q0 0 0 -{s:.1f}Z" fill="{optic}"/>'
        '</g>'
        for x, y, s in beacons
    )
    node_svg = "".join(
        f'<g transform="translate({x} {y})">'
        f'<circle r="{r + 2.2:.1f}" fill="none" stroke="{line}" stroke-width=".6" opacity=".6"/>'
        f'<circle r="{r * 0.55:.1f}" fill="{optic}"/>'
        '</g>'
        for x, y, r in nodes
    )
    reticle_svg = "".join(
        f'<path d="M{x - 4} {y}H{x + 4}M{x} {y - 4}V{y + 4}" stroke="{a}" stroke-width=".65" opacity=".7"/>'
        for x, y in reticles
    )

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="540" height="360" viewBox="0 0 540 360">'
        '<defs>'
        f'<radialGradient id="pg"><stop stop-color="{optic}" stop-opacity=".85"/>'
        f'<stop offset="1" stop-color="{optic}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="rayA" x1="1" y1="0" x2=".12" y2=".92">'
        f'<stop offset="0" stop-color="{a}" stop-opacity=".95"/>'
        f'<stop offset=".52" stop-color="{a}" stop-opacity=".45"/>'
        f'<stop offset="1" stop-color="{a}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="rayB" x1="1" y1="0" x2=".18" y2=".90">'
        f'<stop offset="0" stop-color="{b}" stop-opacity=".9"/>'
        f'<stop offset=".5" stop-color="{b}" stop-opacity=".4"/>'
        f'<stop offset="1" stop-color="{b}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="rayC" x1="1" y1="0" x2=".2" y2=".85">'
        f'<stop offset="0" stop-color="{c_hi}" stop-opacity=".75"/>'
        f'<stop offset=".5" stop-color="{c_hi}" stop-opacity=".28"/>'
        f'<stop offset="1" stop-color="{c_hi}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="veil" x1="1" y1="0" x2=".25" y2=".85">'
        f'<stop offset="0" stop-color="{a}" stop-opacity=".18"/>'
        f'<stop offset=".55" stop-color="{b}" stop-opacity=".07"/>'
        f'<stop offset="1" stop-color="{a}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="orbit" x1="1" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{line}" stop-opacity=".75"/>'
        f'<stop offset=".65" stop-color="{a}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{line}" stop-opacity="0"/></linearGradient>'
        '</defs>'
        f'<g opacity="{gain:.3f}" fill="none">'
        # 28° 斜切棱镜折射光带 + 三色散平行细光线
        '<polygon points="540,8 540,68 186,262 156,232" fill="url(#veil)"/>'
        '<path d="M540 8V27L468 72L264 166Z" fill="url(#rayA)" opacity=".42"/>'
        '<path d="M540 51V68L468 72L376 134Z" fill="url(#rayB)" opacity=".35"/>'
        '<path d="M540 28L468 72L376 134L540 36Z" fill="url(#rayC)" opacity=".25"/>'
        f'<path d="M395 0A145 145 0 0 0 540 145" stroke="{line}" opacity=".53"/>'
        f'<path d="M401 0A139 139 0 0 0 540 139" stroke="{line}" stroke-width="5" stroke-dasharray="1 6" opacity=".55"/>'
        '<path d="M540 16L138 232" stroke="url(#rayA)" stroke-width=".9"/>'
        '<path d="M540 24L154 234" stroke="url(#rayC)" stroke-width=".55"/>'
        '<path d="M540 60L192 256" stroke="url(#rayB)" stroke-width=".85"/>'
        '<path d="M484 0L212 152" stroke="url(#rayA)" stroke-width=".65" stroke-dasharray="2 5"/>'
        # 一段轻盈掠过的偏心椭圆航迹，替代死板大圆盘
        '<path d="M540 278Q412 246 340 128T256 0" stroke="url(#orbit)" stroke-width=".75"/>'
        '<path d="M540 286Q406 254 332 132T246 0" stroke="url(#orbit)" stroke-width=".5" stroke-dasharray="1.5 5"/>'
        # 电路走线 × 星座折线连缀
        f'<path d="M496 36L468 72L424 108L376 134L344 134L322 92M424 108H446V174L394 218M468 72H508L522 86" '
        f'stroke="{line}" stroke-width=".7" opacity=".72"/>'
        f'<path d="M376 134L394 218M446 174L492 144" stroke="{a}" stroke-width=".55" stroke-dasharray="2 4" opacity=".65"/>'
        f'{reticle_svg}{node_svg}{beacon_svg}'
        '</g></svg>'
    )
    return "data:image/svg+xml," + quote(svg, safe="/:,=")


def _artdeco_dome_svg(mode: str, spec: dict) -> str:
    """母题 C：OMP 新会话欢迎页（.sf-fresh）底沿——极细 Art Deco 阶梯拱廊与中央星盘穹顶天际线。"""
    v = spec["vars"]
    line, optic = v["line"], v["optic"]
    a, b = v["prismA"], v["prismB"]
    gain = _motif_gain(mode, dark=0.59, light=0.34)

    # 中央穹顶星芒放射线（从 560, 236 向上半天幕散射并径向渐隐）
    fan_rays = []
    for deg in range(-72, 73, 12):
        if deg == 0:
            continue  # 给日食的暗面留白
        rad = math.radians(deg - 90)
        x1, y1 = 560.0 + 148.0 * math.cos(rad), 236.0 + 148.0 * math.sin(rad)
        x2, y2 = 560.0 + 224.0 * math.cos(rad), 236.0 + 224.0 * math.sin(rad)
        fan_rays.append(f"M{x1:.1f},{y1:.1f}L{x2:.1f},{y2:.1f}")

    # 穹顶经线肋拱
    vault_ribs = (
        '<path d="M430 167H690M413 216H707M459 128H661"/>'
        '<path d="M560 88V236"/>'
        '<path d="M560 88Q498 148 486 236M560 88Q622 148 634 236"/>'
        '<path d="M560 88Q448 148 434 236M560 88Q672 148 686 236"/>'
    )

    # 左右对称 Art Deco 阶梯拱廊（3 组递降拱门 + 纤细柱廊与菱形冠饰）
    def arch_wing(sign: int) -> str:
        # sign = -1 左侧，+1 右侧
        parts = []
        arches = ((208, 122, 68), (294, 142, 62), (374, 164, 54))
        for offset, top_y, span in arches:
            cx = 560 + sign * offset
            lx, rx = cx - span / 2.0, cx + span / 2.0
            spring_y = top_y + 34.0
            parts.append(
                f'<path d="M{lx:.1f} 236V{spring_y:.1f}Q{lx:.1f} {top_y + 8:.1f} {cx:.1f} {top_y:.1f}'
                f'Q{rx:.1f} {top_y + 8:.1f} {rx:.1f} {spring_y:.1f}V236"/>'
                f'<path d="M{lx + 6:.1f} 236V{spring_y + 4:.1f}Q{lx + 6:.1f} {top_y + 14:.1f} {cx:.1f} {top_y + 8:.1f}'
                f'Q{rx - 6:.1f} {top_y + 14:.1f} {rx - 6:.1f} {spring_y + 4:.1f}V236" opacity=".55"/>'
                f'<path d="M{cx:.1f} {top_y - 12:.1f}L{cx + 3:.1f} {top_y - 7:.1f}'
                f'L{cx:.1f} {top_y - 2:.1f}L{cx - 3:.1f} {top_y - 7:.1f}Z" stroke="{a}" stroke-width=".7"/>'
            )
        # 阶梯式 Art Deco 檐口线
        p0, p1, p2, p3 = (560 + sign * 158), (560 + sign * 252), (560 + sign * 334), (560 + sign * 424)
        parts.append(
            f'<path d="M{p0} 236V108H{p1}V130H{p2}V154H{p3}V236" opacity=".52"/>'
        )
        return "".join(parts)

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="250" '
        'viewBox="0 0 1120 250" preserveAspectRatio="xMidYMax meet">'
        '<defs>'
        '<linearGradient id="dfade" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".16" stop-color="#fff" stop-opacity=".85"/>'
        '<stop offset=".5" stop-color="#fff" stop-opacity="1"/>'
        '<stop offset=".84" stop-color="#fff" stop-opacity=".85"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="vfade" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".28" stop-color="#fff" stop-opacity=".75"/>'
        '<stop offset=".88" stop-color="#fff" stop-opacity="1"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        '<mask id="dm"><rect width="1120" height="250" fill="url(#dfade)"/></mask>'
        '<mask id="vm"><rect width="1120" height="250" fill="url(#vfade)"/></mask>'
        f'<linearGradient id="rayU" x1="0" y1="1" x2="0" y2="0">'
        f'<stop offset="0" stop-color="{a}" stop-opacity=".65"/>'
        f'<stop offset="1" stop-color="{a}" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="corona"><stop offset=".44" stop-color="{optic}" stop-opacity=".48"/>'
        f'<stop offset="1" stop-color="{optic}" stop-opacity="0"/></radialGradient></defs>'
        '<g transform="translate(560 45)">'
        '<circle r="45" fill="url(#corona)"/>'
        f'<circle r="30" fill="{v["paper"]}" stroke="{optic}" stroke-width="1.4"/>'
        f'<circle r="36" fill="none" stroke="{line}" stroke-dasharray="1 3" stroke-width="3"/>'
        f'<path d="M-139 0H-40M40 0H139M0 39V43" stroke="{line}" opacity=".7"/>'
        f'<path d="M-90 0l4 -4 4 4 -4 4ZM82 0l4 -4 4 4 -4 4Z" fill="{optic}"/>'
        f'<g transform="translate(-29 -29) scale(.453125)">{badge(mode)}</g>'
        f'<path transform="translate(21 -21)" fill="{v["ink"]}" stroke="{optic}" '
        'd="M0 -20Q1 -1 17 0Q1 1 0 20Q-1 1 -17 0Q-1 -1 0 -20Z"/>'
        '</g>'
        f'<g opacity="{gain:.3f}" mask="url(#dm)" fill="none" stroke="{line}" stroke-width=".95">'
        '<g mask="url(#vm)">'
        f'<path d="{"".join(fan_rays)}" stroke="url(#rayU)" stroke-width=".55"/>'
        # 中央星盘穹顶与棱镜色散顶弧
        '<path d="M412 236A148 148 0 0 1 708 236" stroke-width=".95"/>'
        f'<path d="M410 236A150 150 0 0 1 710 236" stroke="{a}" stroke-width=".7"/>'
        f'<path d="M414.5 236A145.5 145.5 0 0 1 705.5 236" stroke="{b}" stroke-width=".6"/>'
        '<path d="M438 236A122 122 0 0 1 682 236" stroke-dasharray="2 5" opacity=".65"/>'
        f'<g opacity=".58">{vault_ribs}</g>'
        # 两侧 Art Deco 阶梯拱廊
        f'{arch_wing(-1)}{arch_wing(1)}'
        # 地平双发丝底线
        '<line x1="60" y1="236" x2="1060" y2="236" stroke-width=".85"/>'
        f'<line x1="120" y1="242" x2="1000" y2="242" stroke="{a}" stroke-width=".55" opacity=".7"/>'
        '</g></g></svg>'
    )
    return "data:image/svg+xml," + quote(svg, safe="/:,=")


def _overview_astrolabe_svg(mode: str, spec: dict) -> str:
    """Mission Control 与标签总览页的大画布天幕星盘弧。"""
    v = spec["vars"]
    line, optic = v["line"], v["optic"]
    a, b = v["prismA"], v["prismB"]
    radius, rim = 380, 368
    # 以竖直向下为零度，只刻画 viewBox 内的左下弧。
    ticks = []
    for deg in range(7, 75):
        angle = math.radians(deg)
        length = 16 if deg % 10 == 0 else 9 if deg % 5 == 0 else 4
        x, y = -math.sin(angle), math.cos(angle)
        ticks.append(f"M{rim * x:.1f},{rim * y:.1f}l{-length * x:.1f},{-length * y:.1f}")
    indices = "".join(
        f'<g transform="rotate({deg}) translate(0 {rim - 22})">'
        '<path d="M0 6L3.5 0L0 -6L-3.5 0ZM-9 -9H9"/>'
        f'<circle r="1.4" fill="{optic}" stroke="none"/></g>'
        for deg in (30, 60)
    )
    stars = [(-210, 110, 5), (-120, 230, 4), (-320, 140, 3), (-260, 200, 2)]
    lights = "".join(
        f'<g transform="translate({x} {y}) scale({r})"><circle r="2" fill="url(#glow)"/>'
        '<path d="M0-1Q0 0 1 0Q0 0 0 1Q0 0-1 0Q0 0 0-1Z"/></g>'
        for x, y, r in stars
    )
    gain = _motif_gain(mode, dark=0.22, light=0.16)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="360" height="300" viewBox="-400 100 360 300"><defs>'
        f'<radialGradient id="glow"><stop stop-color="{optic}" stop-opacity=".42"/>'
        f'<stop offset="1" stop-color="{optic}" stop-opacity="0"/></radialGradient></defs>'
        f'<g opacity="{gain:.3f}" fill="none" stroke="{line}">'
        f'<circle r="{radius}"/><circle r="{rim}" stroke-width=".8"/>'
        f'<circle r="{radius + 1.8}" stroke="{a}" stroke-width=".75"/>'
        f'<circle r="{radius - 1.8}" stroke="{b}" stroke-width=".65"/>'
        f'<circle r="{radius - 48}" stroke-dasharray="1 5" opacity=".6"/>'
        f'<path stroke-width=".85" d="{"".join(ticks)}"/>{indices}'
        f'<g stroke="none" fill="{optic}">{lights}</g></g></svg>'
    )
    return "data:image/svg+xml," + quote(svg, safe="/:,=")


def _image(width: int, height: int, body: str) -> str:
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}">{body}</svg>')
    return 'url("data:image/svg+xml,' + quote(svg, safe="/:,=") + '")'


def _armillary(mode: str, v: dict) -> str:
    """侧栏压缩可用宽度后，改用紧凑的浑天仪，所有轴线随仪器等比缩放。"""
    line, optic = v["line"], v["optic"]
    ticks = "".join(
        f'<path transform="rotate({deg})" d="M0 -102v{10 if deg % 30 == 0 else 4}"/>'
        for deg in range(0, 360, 10)
    )
    return _image(680, 250, (
        f'<g transform="translate(340 122)" fill="none" stroke="{line}">'
        '<path d="M-325 110H325M-234 110A234 234 0 0 1 234 110M-215 110A215 215 0 0 1 215 110" opacity=".24"/>'
        f'<g opacity=".6"><circle r="103"/><circle r="81"/>{ticks}'
        '<ellipse rx="39" ry="81" transform="rotate(23)"/><ellipse rx="44" ry="81" transform="rotate(-35)"/>'
        '<ellipse rx="81" ry="29" transform="rotate(23)"/><path d="M-43 102L43 -102"/>'
        '<path d="M-36 110H36M-25 115H25M-15 120H15M-182 0H-92M92 0H182"/></g>'
        f'<g stroke="{optic}"><ellipse rx="125" ry="34" transform="rotate(-22)"/>'
        '<ellipse rx="120" ry="30" transform="rotate(-22)" opacity=".48"/>'
        '<circle r="64" stroke-dasharray="1 6" opacity=".72"/>'
        f'<path d="M0 -119l4 9 -4 9 -4 -9ZM-43 98l4 4 -4 4 -4 -4ZM43 -106l4 4 -4 4 -4 -4Z" fill="{optic}"/></g>'
        f'<g stroke="none" transform="translate(-28 -28) scale(.4375)">{badge(mode)}</g></g>'
    ))


def _instrument_art(v: dict) -> str:
    line, optic, hi = v["line"], v["optic"], v["ink"]
    crescent = art("mark-md", "url(#metal)", optic)
    metal = (
        f'<defs><linearGradient id="metal" x1="0" y1="0" x2=".4" y2="1">'
        f'<stop stop-color="{line}"/><stop offset=".33" stop-color="{hi}"/>'
        f'<stop offset=".56" stop-color="{line}"/><stop offset="1" stop-color="{v["lineSoft"]}"/>'
        '</linearGradient></defs>'
    )

    def plate(lettering: str) -> str:
        return _image(214, 46, (
            f'{metal}<path d="M8 2H206L212 8V38L206 44H8L2 38V8Z" fill="{v["chrome"]}" '
            f'stroke="{line}" stroke-opacity=".55"/>'
            f'<path d="M8 6H206M8 40H206M13 23H26M188 23H201" stroke="{line}" stroke-opacity=".32"/>'
            f'<path d="M7 23l3 -3 3 3 -3 3ZM201 23l3 -3 3 3 -3 3Z" fill="{optic}"/>'
            f'<g transform="translate(33 7) scale(.25)">{crescent}</g>'
            f'<path d="M74 13V33" stroke="{line}" opacity=".52"/>'
            f'<g transform="translate(84 6.5) scale(.283)">{art(lettering, "url(#metal)", optic)}</g>'
        ))

    ticks = "".join(f'M{x} 0v{7 if x % 40 == 0 else 3}' for x in range(8, 400, 8) if abs(x - 200) > 14)
    scale = _image(400, 14, (
        f'<path d="M0 .5H400{ticks}" stroke="{line}" stroke-opacity=".58"/>'
        f'<path d="M190 4Q200 4 200 14Q200 4 210 4Q200 4 200 -4Q200 4 190 4" fill="{optic}"/>'
    ))
    return f'''    --meryu-signature: {plate("type-perihelion")};
    --meryu-plaque: {plate("type-culmination")};
    --meryu-scale: {scale};'''


def section_workbench() -> str:
    return """/* 铭牌只用横栏弹性余量；竖栏随列表滚动，不占用查找框或标签的点击区。 */
html.tabs-h:not(.tn-phone) #tabbar .tb-sp {
    height: 32px;
    background: var(--meryu-signature) no-repeat center / contain;
}

html.tabs-v:not(.tn-phone) #sidebar nav.tn-vt::before {
    content: "";
    display: block;
    flex: none;
    height: 46px;
    background: var(--meryu-plaque) no-repeat center / contain;
    pointer-events: none;
}

html.tabs-v #sidebar {
    background-image: linear-gradient(170deg, rgb(from var(--meryu-line) r g b/9%), transparent 220px),
        linear-gradient(0deg, rgb(from var(--meryu-optic) r g b/6%), transparent 40%);
}

html.tabs-v .tn-vt .nav-row.on:not([data-tc]) {
    background-color: rgb(from var(--meryu-line) r g b/12%);
    background-image: linear-gradient(105deg, rgb(from var(--meryu-line) r g b/12%), transparent 72%);
    box-shadow: inset 3px 0 0 var(--meryu-line), inset 0 0 0 1px rgb(from var(--meryu-line) r g b/32%);
}

html.tabs-v .tn-vt .nav-row.on:not([data-tc]) > .lbl,
.tn-cmdk .ck-top > .ico, .tn-cmdk .tn-pl-item:not(.danger) mark {
    color: var(--meryu-line);
}

.tn-cmdk .ck-top {
    background-image: var(--meryu-scale),
        linear-gradient(110deg, rgb(from var(--meryu-optic) r g b/12%), transparent 50%, rgb(from var(--meryu-line) r g b/9%));
    background-size: 64% 11px, 100% 100%;
    background-position: center top, center;
    background-repeat: no-repeat;
    border-bottom-color: rgb(from var(--meryu-optic) r g b/32%);
}

.tn-cmdk .tn-pl-item:not(.danger)[aria-selected='true'] {
    background-color: rgb(from var(--meryu-optic) r g b/12%);
    background-image: linear-gradient(90deg, rgb(from var(--meryu-optic) r g b/9%), transparent 70%);
    box-shadow: inset 3px 0 0 var(--meryu-optic), inset 0 0 0 1px rgb(from var(--meryu-optic) r g b/38%);
}

.tn-cmdk .tn-pl-item:not(.danger)[aria-selected='true'] :is(.kbd, .ck-ic:not(.deck)) {
    color: var(--meryu-optic-ink);
}

.tn-cmdk .tn-pl-item:not(.danger)[aria-selected='true'] .kbd {
    background-color: var(--meryu-paper);
}

/* 只强调正常采样的末柱，不改历史峰值、各仪表的占比或告警语义。 */
#widgetbar {
    background-image: linear-gradient(90deg, rgb(from var(--meryu-line) r g b/10%), transparent 48%,
        rgb(from var(--meryu-optic) r g b/9%));
    box-shadow: inset 0 1px 0 rgb(from var(--meryu-line) r g b/24%);
}

#widgetbar .wg-cpu-col.now:not(.warn, .bad, .none) {
    --wg-cpu-ink: var(--meryu-optic);
}

#widgetbar .wg:is([data-widget='memory'], [data-widget='disk']):not([data-level], [data-tone]) {
    --wg-fill: var(--meryu-optic);
}

#widgetbar .wg-clock-dial .wg-clock-pin {
    fill: var(--meryu-line);
}

#widgetbar .wg-clock-dial .wg-clock-mh {
    stroke: var(--meryu-optic);
}"""


def _instruments(v: dict) -> str:
    divisions = "".join(
        f'<path transform="rotate({i * 6})" d="M0 -48v{8 if i % 5 == 0 else 3}" '
        f'stroke-width="{1.8 if i % 5 == 0 else .7}"/>'
        for i in range(60)
    )
    dial = _image(112, 112, (
        f'<g transform="translate(56 56)" stroke="{v["line"]}" fill="none">'
        f'<circle r="54" fill="{v["paper"]}"/><circle r="50" opacity=".35"/>'
        f'<circle r="36" opacity=".36" stroke-dasharray="1 4"/>{divisions}'
        f'<path d="M0 -53l3 4 -3 4 -3 -4Z" fill="{v["optic"]}"/>'
        f'<g stroke="none" transform="translate(-8 10) scale(.125)">{art("mark-md", v["line"], v["optic"])}</g></g>'
    ))
    return f"""/* 卡片的 --v 来自宿主。两条进度在观测窗内共用轴心，数字始终可读。 */
.wgc[data-widget='meryu/clock'] .wgc-plugin-rows:has([data-id='hour']) {{
    position: relative;
    box-sizing: border-box;
    height: 130px;
    padding: 8px 12px 8px 136px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    background: {dial} no-repeat 12px 8px / 112px 112px;
}}

.wgc[data-widget='meryu/clock'] :is([data-id='hour'], [data-id='minute']) {{
    flex-direction: column;
    align-items: flex-start;
    flex-wrap: nowrap;
    gap: 0;
    padding: 0;
}}

.wgc[data-widget='meryu/clock'] [data-id='hour'] .wgc-plugin-v {{
    font-size: 26px;
    line-height: 32px;
    color: var(--meryu-line);
}}

.wgc[data-widget='meryu/clock'] :is([data-id='hour'], [data-id='minute']) .wgc-meter {{
    position: absolute;
    left: 12px;
    top: 8px;
    width: 112px;
    height: 112px;
    background: transparent;
    pointer-events: none;
}}

.wgc[data-widget='meryu/clock'] :is([data-id='hour'], [data-id='minute']) .wgc-fill {{
    inset: 25px 54px 56px;
    width: 4px;
    clip-path: none;
    transform-origin: center bottom;
    transform: rotate(calc(var(--v) * 360deg));
    background: var(--meryu-line);
    transition: none;
}}

.wgc[data-widget='meryu/clock'] [data-id='minute'] .wgc-fill {{
    inset: 15px 55px 56px;
    width: 2px;
    background: var(--meryu-optic);
}}

.wgc[data-widget='meryu/clock'] [data-id='minute'] .wgc-meter::after {{
    content: "";
    position: absolute;
    inset: 53px;
    border-radius: 50%;
    background: var(--meryu-line);
    box-shadow: 0 0 0 1px var(--meryu-paper);
}}

.wgc:is([data-widget^='meryu/'], [data-widget='cpu'], [data-widget='clock'],
    [data-widget='agents'], [data-widget^='usage:']) .wgc-head {{
    background: var(--meryu-scale) no-repeat center top / 66% 8px,
        linear-gradient(110deg, rgb(from var(--meryu-line) r g b/12%), transparent 70%);
}}

.wgc[data-widget='meryu/moon'] [data-id='phase'] .wgc-plugin-v,
.wgc[data-widget='clock'] .wgc-clock-month,
.wgc[data-widget='clock'] .wgc-num {{
    color: var(--meryu-line);
}}

.wgc[data-widget='meryu/moon'] [data-id='phase'] .wgc-plugin-v {{
    font-size: 17px;
    line-height: 28px;
}}

.wgc[data-widget^='meryu/'] .wgc-meter:not([data-level]),
.wgc[data-widget='cpu'] .wgc-spark:not([data-level]) {{
    --wgc-fill: var(--meryu-optic);
}}

.wgc[data-widget='cpu'] .wgc-cpu-cf:not([data-level]) {{
    background: linear-gradient(var(--meryu-optic), rgb(from var(--meryu-optic) r g b/40%));
}}

#widgetbar .wg[data-plugin='meryu'] {{
    --wg-fill: var(--meryu-optic);
}}

#widgetbar .wg[data-plugin='meryu'] .wg-ico {{
    color: var(--meryu-line);
}}

#widgetbar .wg[data-widget^='usage:'] [data-level='ok'] {{
    --u: var(--meryu-optic);
    --uv: var(--meryu-optic-ink);
}}

#widgetbar .wg-agents-dot[data-group='working'] {{
    --ag: var(--meryu-optic);
    box-shadow: 0 0 4px rgb(from var(--meryu-optic) r g b/72%);
    transform: rotate(45deg);
    border-radius: 1px;
}}

@media (prefers-reduced-motion: reduce) {{
    #widgetbar .wg-agents-dot[data-group='working'] {{
        animation: none;
    }}
}}"""


def section_atmosphere_and_optics(mode: str, spec: dict) -> str:
    dark = mode == "dark"
    v = spec["vars"]
    effects = spec["effects"]
    horology = _horology_corner_svg(mode, spec)
    prism_chart = _prism_constellation_svg(mode, spec)
    artdeco_dome = _artdeco_dome_svg(mode, spec)
    overview = _overview_astrolabe_svg(mode, spec)

    start, middle, end = (
        ("var(--meryu-optic)", "var(--meryu-line)", v["opticPale"])
        if dark
        else ("var(--meryu-line)", "var(--meryu-prism-a)", "var(--meryu-prism-b)")
    )

    def apple_shadow(
        contact_blur: float,
        near_y: int,
        near_blur: float,
        far_y: int,
        far_blur: float,
        far_spread: int,
        alphas: tuple[float, float, float],
    ) -> str:
        c_a, n_a, f_a = alphas
        return (
            f"0 0 0 0.5px var(--pop-edge), "
            f"0 1px {contact_blur:g}px rgb(from var(--meryu-shadow-tint) r g b/{c_a:g}%), "
            f"0 {near_y}px {near_blur:g}px rgb(from var(--meryu-shadow-tint) r g b/{n_a:g}%), "
            f"0 {far_y}px {far_blur:g}px {far_spread}px rgb(from var(--meryu-shadow-tint) r g b/{f_a:g}%)"
        )

    rim = (
        """linear-gradient(180deg,
        rgb(from var(--meryu-prism-hi) r g b/14%),
        rgb(from var(--meryu-white) r g b/4%) 120px,
        rgb(from var(--meryu-line) r g b/6%))"""
        if dark
        else """linear-gradient(180deg,
        rgb(from var(--meryu-white) r g b/96%),
        rgb(from var(--meryu-prism-a) r g b/22%) 120px,
        rgb(from var(--meryu-white) r g b/66%))"""
    )
    pop_shadow = apple_shadow(2, 3, 8, 8, 21, -7, (38, 34, 58) if dark else (2, 3.5, 10))
    pop_shadow_busy = apple_shadow(2.5, 3, 10, 8, 26.25, -7, (58, 52, 86) if dark else (3, 5.5, 16))
    modal_shadow = apple_shadow(3, 4, 10, 10, 24, -8, (42, 38, 64) if dark else (1.5, 3, 12))
    modal_shadow_busy = apple_shadow(3.75, 4, 12.5, 10, 30, -8, (64, 58, 92) if dark else (2.5, 4.8, 19))
    brand_grad = (
        "linear-gradient(135deg, var(--meryu-optic), var(--meryu-line))"
        if dark
        else "linear-gradient(135deg, var(--meryu-line), var(--meryu-prism-a))"
    )
    active_tab = "html.tabs-h:not(.lay-rail) #tabbar .tb-tabs:not(.flying) .tt.on:not(.leaving, [data-tc])"
    light_seg = (
        ""
        if dark
        else """/* 浅色设置页分段开关：选中项用纯白浮块，一眼清晰且贴合 macOS 物理隐喻。 */
.pf.sheet .pf-seg .mthumb,
.pf.sheet .seg.mode-seg .mthumb {
    background: var(--meryu-card);
    box-shadow: 0 1px 2px rgb(from var(--meryu-shadow-tint) r g b/10%),
        0 0 0 0.5px var(--l2);
}

"""
    )
    return f'''/* 挂入 Tern 原生玻璃材质层：100% 沿用原生连续曲率与层级，只校准色温、棱镜边缘反光与蓝相景深。 */
html:root.tn-themed {{
    --meryu-white: {v["white"]};
    --meryu-scrim: {v["scrim"]};
    --topbar-bg: {v["shell"]};
    --bg-1: {v["well"]};
    --bg-4: var(--meryu-card);
    --bg-5: {effects["raised"]};
    --bg-6: var(--meryu-card);
    --accent-ink: var(--meryu-line);
    --accent-ring: rgb(from var(--meryu-optic-beam) r g b/55%);
    --row-focus: inset 0 0 0 1px var(--accent-ring);
    --row-cur: {effects["selected"]};
    --tv-sel: {effects["selection"]};
    --tv-sel-a: var(--tv-sel);
    --tv-sel-b: var(--tv-sel);
    --grad: {brand_grad};
    --l1: {effects["seam"]};
    --l2: rgb(from var(--meryu-line-cool) r g b/10%);
    --l3: rgb(from var(--meryu-line-cool) r g b/15%);
    --l4: rgb(from var(--meryu-line-cool) r g b/23%);
    --fill-1: rgb(from var(--meryu-line-cool) r g b/3.2%);
    --fill-2: rgb(from var(--meryu-line-cool) r g b/6.2%);
    --fill-3: rgb(from var(--meryu-line-cool) r g b/10%);
    --fill-4: rgb(from var(--meryu-line-cool) r g b/{15 if dark else 14.5}%);
    --glass-tint: {effects["glass"]};
    --composer-face: rgb(from var(--meryu-card) r g b/{66 if dark else 76}%);
    --rim: {rim};
    --pop-edge: {effects["cardBorderStrong"]};
    --pop-shadow: {pop_shadow};
    --pop-shadow-busy: {pop_shadow_busy};
    --modal-shadow: {modal_shadow};
    --modal-shadow-busy: {modal_shadow_busy};
    --card-shadow: 0 0 0 1px {effects["cardBorder"]}, 0 1px 2px {effects["shadow"]};
    --modal-dim: rgb(from var(--meryu-scrim) r g b/{46 if dark else 34}%);
    --modal-dim-filter: blur(4px);
    --meryu-horology: url("{horology}");
    --meryu-prism-chart: url("{prism_chart}");
    --meryu-deco-dome: url("{artdeco_dome}");
{_instrument_art(v)}
}}

html:root.tn-themed.tabs-v {{
    --meryu-deco-dome: {_armillary(mode, v)};
}}

@media (prefers-contrast: more) {{
    html:root.tn-themed,
    html:root.tn-themed.inactive {{
        --glass-tint: var(--bg-6);
        --composer-face: var(--bg-6);
    }}
}}

@media (prefers-reduced-motion: reduce) {{
    html:root.tn-themed {{
        --modal-dim-filter: none;
    }}
}}

/* 设置页滚动底沿柔和渐隐，避免最末项被弹窗底边硬截断。 */
.tn-stage > .pf.sheet .pf-scroll {{
    padding-bottom: 44px;
    mask-image: linear-gradient(#000 calc(100% - 54px), transparent);
}}

{light_seg}/* 多分屏顶部聚焦细丝：彻底压过原生满宽渐变，改成两端羽化至透明的居中青光细丝。 */
html.tn-themed .tn-stage .tn-pane.headed.multi .tn-head > .tn-focus::before,
html.tn-themed .tn-stage .tn-pane.multi:not(.headed) .tn-body > .tn-focus::before,
html.tn-themed .tn-stage .tn-pane.pip .tn-head > .tn-focus::before {{
    background: linear-gradient(90deg, transparent 14%,
        rgb(from var(--meryu-optic-beam) r g b/{52 if dark else 38}%) 32%,
        rgb(from var(--meryu-optic-beam) r g b/{92 if dark else 82}%) 50%,
        rgb(from var(--meryu-optic-beam) r g b/{52 if dark else 38}%) 68%,
        transparent 86%) !important;
}}

/* 紧凑分屏标签可能只有图标，没有可见标题。 */
{active_tab} > .tx > .nm {{
    color: var(--meryu-line);
}}

{active_tab} {{
    background-color: rgb(from var(--meryu-line) r g b/{15 if dark else 10}%);
    background-image: linear-gradient(90deg, transparent, var(--meryu-line) 28%, var(--meryu-optic) 74%, transparent),
        linear-gradient(115deg, rgb(from var(--meryu-line) r g b/13%), transparent 56%, rgb(from var(--meryu-optic) r g b/9%));
    background-size: 100% 2px, 100% 100%;
    background-position: bottom center, center;
    background-repeat: no-repeat;
    box-shadow: inset 0 0 0 1px rgb(from var(--meryu-line) r g b/44%);
}}

.tn-stage .tn-pane.on.headed.multi > .tn-head {{
    background-image: linear-gradient(100deg, rgb(from var(--meryu-line) r g b/14%), transparent 52%,
        rgb(from var(--meryu-optic) r g b/7%));
}}

/* 运行态星轨：借用 Tern 原生周长光环，切换为 Meryu 昼夜光学色带。 */
.tn-pane.working:not(.finished, .recording, .attn-waiting) .tn-glow {{
    --tn-glow-stops: {start} 0%, {middle} 36%, {end} 64%, {start} 100%;
}}

/* 母题 B：终端主画布最右下角单实例（.foot.edge-r 仅命中窗口右下角唯一窗格，分屏不复制）——机械钟表擒纵轮与星轨游标。 */
html.tn-themed .tn-stage .tn-pane.foot.edge-r:not(.pip, .glimpse, .file) > .tn-body > .tv:not(:has(.sf-chat-reader, .sf-chat-spine, .sf-chat-console))::before {{
    content: "";
    display: block;
    position: absolute;
    inset: 0;
    z-index: 1;
    pointer-events: none;
    background-image: var(--meryu-horology);
    background-position: right 0 bottom 0;
    background-size: 300px 300px;
    background-repeat: no-repeat;
}}

/* 星图固定在窗格，不跟随长对话滚动。排除回放切换时仍在树中的旧会话。 */
html.tn-themed .tn-stage .tn-pane > .tn-body > .tv:has(.tv-block:not(.gone) > .sf-main.sf-chat-reader:not(.sf-fresh))::before {{
    content: "";
    display: block;
    position: absolute;
    inset: 0;
    z-index: 1;
    pointer-events: none;
    background-image: var(--meryu-prism-chart),
        radial-gradient(ellipse at 100% 0%, rgb(from var(--meryu-prism-a) r g b/{10 if dark else 12}%), transparent 47%);
    background-position: right top, center;
    background-size: 405px 270px, 100% 100%;
    background-repeat: no-repeat;
}}

/* 用宿主的输入区高度给穹顶留出下半屏净空，宽屏和窄分屏都保持日食环正圆。 */
html.tn-themed .tn-stage .tn-pane > .tn-body > .tv:has(.tv-block:not(.gone, .cramped) > .sf-main.sf-chat-reader.sf-fresh)::before {{
    content: "";
    display: block;
    position: absolute;
    inset: calc(50% + var(--tv-dock-h, 148px) / 2 + 40px) 0 0;
    z-index: 1;
    pointer-events: none;
    background-image: var(--meryu-deco-dome),
        radial-gradient(ellipse at 50% 100%, rgb(from var(--meryu-prism-a) r g b/12%), transparent 57%);
    background-position: center bottom, center;
    background-size: contain, 100% 100%;
    background-repeat: no-repeat;
}}

@media (prefers-contrast: more) {{
    #panel .tn-stage .tn-pane > .tn-body > .tv::before {{
        background-image: none;
    }}
}}

/* Mission Control 与标签总览：在开阔天幕画布铺开完整观测窗星盘弧与冷蓝光晕。 */
.tp .tp-mc, .tp .tp-strip {{
    background-image: url("{overview}"),
        linear-gradient(rgb(from var(--meryu-prism-a) r g b/{5 if dark else 7}%), transparent 42%),
        radial-gradient(ellipse at 50% 45%, rgb(from var(--meryu-paper) r g b/72%) 35%,
            rgb(from var(--meryu-vignette) r g b/{88 if dark else 68}%));
    background-position: right top, center, center;
    background-size: 360px 300px, 100% 100%, 100% 100%;
    background-repeat: no-repeat;
}}

@media (prefers-contrast: more) {{
    .tp .tp-mc, .tp .tp-strip, html.tabs-h:not(.tn-phone) #tabbar .tb-sp,
    html.tabs-v:not(.tn-phone) #sidebar nav.tn-vt::before {{
        background-image: none;
    }}
}}'''


def section_omp_seal_and_motion(mode: str, spec: dict) -> str:
    dark = mode == "dark"
    chat = ".sf-main:is(.sf-chat-reader, .sf-chat-spine, .sf-chat-console)"
    markdown = f"{chat} :is([data-role^='omp.assistant'], [data-role='omp.user']) .sf-md .md"
    editor = ".sf-dock .sf-col[data-role^='omp.editor'] .sf-editor"
    caret = f"{editor}.focused:not(.hosted, .readonly, [data-mode='normal'], [data-mode='visual']) .sf-caret"
    fields = f""".tn-cmdk .ck-top > input, #sidebar .tn-vt-find input, .ft .ft-filter input,
.pf .pf-search input, {editor}"""
    readings = """#widgetbar :is(.wg-clock-h, .wg-disk-num, .wg-gpu-mem-n, .wg-network-n, .wg-load-o) > .wg-fig-v,
#widgetbar .wg[data-widget='load']:not([data-style='cores']) .wg-load-v > .wg-fig-v,
#widgetbar .wg-clock-m, #widgetbar .wg-size-pair > .wg-size-n,
#widgetbar .wg[data-style='cols'] > .wg-size-n"""
    return f'''/* 复用原生玻璃的外缘，折叠输入框时也不改变布局或上下文轨。 */
.sf-dock.sf-chat-reader .sf-col[data-role='omp.editor'] {{
    background-image: linear-gradient(118deg, rgb(from var(--meryu-optic) r g b/{9 if dark else 6}%),
        transparent 40%, rgb(from var(--meryu-line) r g b/{8 if dark else 5}%));
    box-shadow: inset 0 0 0 1px rgb(from var(--meryu-optic) r g b/32%),
        0 5px 18px rgb(from var(--meryu-shadow-tint) r g b/{36 if dark else 12}%);
}}

.tn-pane.on .sf-dock.sf-chat-reader .sf-col[data-role='omp.editor']:has(.sf-editor.focused) {{
    box-shadow: inset 0 0 0 1px rgb(from var(--meryu-optic) r g b/60%),
        inset 0 -2px 0 rgb(from var(--meryu-line) r g b/55%),
        0 5px 22px rgb(from var(--meryu-optic) r g b/{10 if dark else 7}%);
}}

.sf-main.sf-chat-reader .sf-card[data-role='omp.user'] > .sf-card-body {{
    background-color: var(--meryu-card);
    background-image: linear-gradient(105deg, rgb(from var(--meryu-line) r g b/5%), rgb(from var(--meryu-line) r g b/13%));
    box-shadow: inset -2px 0 0 var(--meryu-line), inset 0 0 0 1px rgb(from var(--meryu-line) r g b/26%);
}}

.sf-main.sf-fresh.sf-chat-reader {{
    --rd-omp: var(--meryu-line), var(--meryu-prism-b), var(--meryu-optic), var(--meryu-prism-a);
}}

/* 行记：状态只改变强调色，不切换工具卡布局。进度线、退出码和折叠由 Reader 绘制。 */
@media (prefers-contrast: no-preference) {{
    html:not(.tn-phone) .sf-main.sf-chat-reader {{
        .sf-tool {{
            --bg-4: var(--meryu-paper);
        }}
        .sf-tool [data-role='omp.run'] {{
            --run-r: 0px;
            --run-py: 6px;
            --run-line: var(--omp-border);
        }}
        .sf-tool.card .sf-tool-head:not(:hover),
        .sf-work-head:not(:hover) {{
            background: linear-gradient(90deg, var(--meryu-line), transparent 78%) no-repeat left bottom / 100% 1px;
            border-radius: 0;
        }}
        .sf-tool.st-done .sf-tool-title,
        .sf-work-label {{
            color: var(--meryu-line);
            font-weight: 650;
        }}
        .sf-tool-title, .sf-work-text {{
            font-family: var(--mono);
            font-size: 12px;
        }}
        .sf-tool-body .sf-ansi {{
            box-shadow: inset 0 1px 0 var(--omp-border), inset 0 -1px 0 var(--omp-border);
        }}
        .sf-work-row {{
            box-shadow: inset 0 -1px 0 rgb(from var(--t3) r g b/13%);
        }}
        .sf-work-cmd, .sf-tool-time {{ color: var(--t2); }}
        .sf-tool.st-error .sf-tool-title {{ color: var(--omp-error); }}
    }}
}}

.sf-dock .sf-meter[data-role='omp.composer.context'] {{
    --ctx-fill: var(--meryu-optic);
}}

/* 修齐桌面端上下文阈值刻度针与图标呼吸距：针脚收在顶沿高光上方 2px，彻底避免浅色 --rim 切穿针体。 */
html:not(.tn-phone) .sf-dock.sf-chat-reader .sf-meter[data-role='omp.composer.context'] .sf-mt-mark {{
    top: -5px;
    bottom: 2px;
}}

html:not(.tn-phone) .sf-dock.sf-chat-reader .sf-meter[data-role='omp.composer.context'] .sf-mt-mark.icon > svg {{
    bottom: calc(50% + 5px);
}}

/* OMP 阅读色阶校准：浅色青墨稳过 6.5:1，行内代码柔和无硬框，保留原生 5px 圆角。 */
{markdown} {{
    a {{
        color: var(--meryu-optic-ink);
    }}
    a:hover {{
        text-decoration-color: rgb(from var(--meryu-optic-ink) r g b/55%);
    }}
    :not(pre) > code {{
        color: var(--meryu-optic-ink);
        background: rgb(from var(--meryu-optic) r g b/{9 if dark else 8}%);
    }}
    blockquote {{
        border-left-color: var(--meryu-line);
    }}
}}

/* 合刊：保留简牍的段落节奏，用衬线标题分节，用细列线对齐读数。 */
@media (prefers-contrast: no-preference) {{
    html:not(.tn-phone) .sf-main.sf-chat-reader {{
        &:not(.sf-h-annotated) [data-role='omp.assistant'] > .sf-md .md {{
            :is(h1, h2) {{ font-size: 19px; }}
            h3 {{ font-size: 16px; }}
        }}
        [data-role='omp.assistant'] > .sf-md .md {{
            line-height: 1.55;
            :is(h1, h2, h3, h4) {{
                font-family: 'Source Serif 4', 'Noto Serif CJK SC', 'Songti SC', serif;
                font-weight: 700;
                letter-spacing: .03em;
            }}
            :is(h1, h2) {{
                color: var(--meryu-line);
                padding-bottom: 5px;
                background: linear-gradient(90deg, rgb(from var(--meryu-line) r g b/55%), transparent 62%) no-repeat left bottom / 100% 1px;
            }}
            :is(h3, h4) {{ margin: 6px 0 3px; }}
            strong {{ font-weight: 700; }}
            ul:not(.tasks) > li::before {{ background: var(--meryu-line); }}
            blockquote {{
                border-left-width: 1px;
                padding-left: 12px;
                color: var(--t2);
            }}
            .tbl {{ margin-bottom: 4px; }}
            table :is(th, td) {{ padding: 2px 10px; font-variant-numeric: tabular-nums; }}
            th {{
                background: rgb(from var(--meryu-optic) r g b/9%);
                color: var(--meryu-optic-ink);
            }}
            :is(th, td) + :is(th, td) {{
                box-shadow: inset 1px 0 0 rgb(from var(--meryu-optic) r g b/25%);
            }}
            .code {{
                --fence-radius: 4px;
                --rd-ring: var(--l1);
                background: var(--meryu-paper);
            }}
            .code-head {{
                background: var(--meryu-paper);
                color: var(--meryu-line);
                font-family: var(--mono);
            }}
            .code pre {{ padding: 8px 13px; }}
        }}
        .sf-section[data-role^='omp.thinking'] > .sf-section-body {{
            font-style: normal;
            .sf-step-head {{ color: var(--t2); }}
            .sf-step-n {{ color: var(--meryu-line); }}
        }}
    }}
}}

/* 朱砂克制用色：只落在当前介入目标与激活危险项，不动任何控件形状。 */
.tn-pane.tn-nd-locate {{
    outline-color: var(--meryu-seal);
}}

.tn-stage:not(:has(> .tn-pane.tn-nd-locate)) > .tn-pane.on:focus-within .tn-exit {{
    color: var(--meryu-seal);
}}

.tn-nd .tn-nd-card.t-late .tn-nd-eyt {{
    color: var(--meryu-line);
}}

.tn-cmdk .tn-pl-dot,
.tp .tp-card.alert .tp-label::after, .tp .tp-blk.alert .tp-bh::before {{
    background-color: var(--meryu-line);
    box-shadow: none;
}}

.tn-pl-item[aria-selected='true'] .tn-pl-dot,
.tn-pl-list:not(:has(.sel .tn-pl-dot, .danger.sel)) .tn-pl-item:nth-child(1 of .tn-pl-item:has(.tn-pl-dot)) .tn-pl-dot,
.tp .tp-card.alert.sel .tp-label::after, .tp .tp-blk.alert.sel .tp-bh::before,
.tp-strip:not(:has(.alert.sel)) .tp-card:nth-child(1 of .tp-card.alert) .tp-label::after,
.tp-mc:not(:has(.alert.sel)) .tp-group:nth-child(1 of .tp-group:has(.tp-blk.alert))
    .tp-tab:nth-child(1 of .tp-tab:has(.tp-blk.alert)) .tp-blk:nth-child(1 of .tp-blk.alert) .tp-bh::before {{
    background-color: var(--meryu-seal);
}}

.tn-cmdk .tn-pl-item.danger[aria-selected='true'] :is(.ck-ic, .ck-label, mark),
.tn-pl-acts .icon-btn.danger:hover,
.pop .mi.danger:not(.dis):is(.sel, :hover),
.pop .mi.danger:not(.dis):is(.sel, :hover) .ico {{
    color: var(--meryu-seal);
}}

.mdl.danger .mdl-go.bad {{
    background: var(--meryu-seal);
    color: var(--meryu-paper);
}}

/* Stencil 原生微动效：状态栏数字平滑滚动 + 输入框柔和呼吸光标。 */
{readings} {{
    -stencil-text-effect: numeric;
    -stencil-text-duration: 180ms;
}}

{fields} {{
    -stencil-caret-animation: breathe;
}}

@keyframes meryu-caret-breathe {{
    0%, 61%, 100% {{ opacity: 1; }}
    68%, 93% {{ opacity: 0.18; }}
}}

{caret} {{
    animation: meryu-caret-breathe 1s ease-in-out infinite;
}}

@media (prefers-reduced-motion: reduce) {{
    {readings} {{
        -stencil-text-effect: none;
    }}
    {fields} {{
        -stencil-caret-animation: steady;
    }}
    {caret},
    .tn-pane.working:not(.finished, .recording) .tn-glow,
    .tn-pane.working:not(.finished, .recording) .tn-glow :is(.tn-glow-ring, .tn-glow-band) {{
        transition: none;
        animation: none;
    }}
}}'''


def render_css(mode: str, spec: dict, base: str = "meryu") -> str:
    sections = (
        header_and_tokens(mode, spec, base),
        section_syntax_clarity(mode, spec),
        section_atmosphere_and_optics(mode, spec),
        section_workbench(),
        surfaces(mode, spec),
        _instruments(spec["vars"]),
        section_omp_seal_and_motion(mode, spec),
    )
    return "\n\n".join(sections) + "\n"


# 字符串和未加引号的图片地址不是 CSS 声明，单独检查其中的 SVG。
_LITERAL = re.compile(
    r'''/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|data:image/svg\+xml[^\s)]*''',
    re.I | re.S,
)
_UNSUPPORTED = re.compile(
    r"@(?:property|supports)(?![\w-])"
    r"|(?<![\w-])(?:aspect-ratio|grid-template-areas|min-width|min-height)\s*:"
    r"|(?<![\w-])(?:counter|linear)\s*\(",
    re.I,
)


def _validate_svg(uri: str) -> None:
    header, payload = uri.split(",", 1)
    data = unquote_to_bytes(payload)
    if header.lower().endswith(";base64"):
        data = base64.b64decode(data, validate=True)
    root = ET.fromstring(data)
    if any(node.tag.rsplit("}", 1)[-1].lower() == "text" for node in root.iter()):
        raise ValueError("禁止使用 <text> 标签")


def validate_css(mode: str, css_text: str, base: str = "meryu") -> list[str]:
    errors = []
    expected = f'@import "{mode}-{base}";'
    start = re.match(r"(?:\s+|/\*.*?\*/)*", css_text, re.S).end()
    if not css_text.startswith(expected, start):
        errors.append(f"{mode}: 首条语句必须是 {expected}")
    if "\u2011" in css_text:
        errors.append(f"{mode}: 请用 ASCII 连字符替代 U+2011")

    def check_literal(match: re.Match) -> str:
        value = match.group()
        if value[0] in "\"'":
            value = re.sub(r'''\\(["'\\])''', r"\1", value[1:-1])
        if value.lower().startswith("data:image/svg+xml"):
            try:
                _validate_svg(value)
            except (ValueError, ET.ParseError, LookupError) as exc:
                line = css_text.count("\n", 0, match.start()) + 1
                errors.append(f"{mode}:{line}: 内嵌 SVG 无效: {exc}")
        return " "

    code = _LITERAL.sub(check_literal, css_text)
    for match in _UNSUPPORTED.finditer(code):
        errors.append(f"{mode}: Tern 不支持 {match.group().rstrip(':')}")
    return errors
