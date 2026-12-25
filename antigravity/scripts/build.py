#!/usr/bin/env python3
"""从共享色板生成 Meryu 的 Antigravity 主题与壁纸。

运行：uv run --no-project python scripts/build.py
产物：themes/*.json、assets/*.svg 均由本脚本派生，禁止手改。
色相沿用博客 Liushenwuzhu-Alpaca.github.io/src/styles/global.css 的昼夜双主场。
"""

import base64
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT.parent))

from scripts.identity import art, badge
from scripts.palette import PALETTES, contrast, flatten

G2_MASK = ROOT / "assets" / "src" / "lens-g2-mask.webp"
LABELS = {"night": "Meryu Nocturne", "day": "Meryu Glacier"}


def _mode(mode: str) -> dict:
    palette = PALETTES[mode]
    v, effects = palette["vars"], palette["effects"]
    dark = mode == "dark"
    return {
        "mode": mode,
        "seeds": {
            "background": v["paper"],
            "foreground": v["ink"],
            "primary": v["line"],
            "primaryForeground": v["primaryInk"],
            "codeForeground": v["opticSoft"],
            "sidebar": v["chrome"],
            "card": effects["glass"],
            "homeGlow": effects["glow"],
            "border": effects["border"],
            "cardBorder": effects["cardBorder"],
            "link": v["optic"],
            "success": v["mint"],
            "warning": v["ember"],
            "error": v["seal"],
            "sidebarStrong": v["shell"],
            "cardStrong": v["card"],
            "borderStrong": effects["borderStrong"],
            "cardBorderStrong": effects["cardBorderStrong"],
        },
        "syntax": palette["syntax"],
        "art": {
            "mode": mode,
            "base": v["paper"],
            "deep": v["shell"],
            "line": v["line"],
            "optic": v["beam"],
            "ink": v["artInk"],
            "faint": v["inkFaint"],
            "warm": v["warm"],
            "sky": v["sky"],
            "sky_alpha": 0.075 if dark else 0.65,
            "prism_a": v["prismA"],
            "prism_b": v["prismB"],
            "core": v["white"],
            "core_alpha": 0.03 if dark else 0.45,
            "vignette": v["vignette"],
            "vignette_alpha": 0.4 if dark else 0.25,
            "haze": v["sky"],
            "haze_alpha": 0.025 if dark else 0.35,
            "floor": v["vignette"] if dark else v["paper"],
            "floor_alpha": 0.22 if dark else 0,
            "arc_gain": 0.85 if dark else 1.15,
            "k": 1.0 if dark else 0.8,
        },
    }


MODES = {"night": _mode("dark"), "day": _mode("light")}


def audit(name: str, spec: dict) -> list[str]:
    s, syn = dict(spec["seeds"]), spec["syntax"]
    s["card"] = flatten(s["card"], s["background"])
    checks = [
        ("foreground/background", s["foreground"], s["background"], 4.5),
        ("foreground/card", s["foreground"], s["card"], 4.5),
        ("primaryForeground/primary", s["primaryForeground"], s["primary"], 4.5),
    ]
    for key in ("codeForeground", "link", "success", "warning", "error"):
        for surface in ("background", "card"):
            checks.append((f"{key}/{surface}", s[key], s[surface], 3.0))
    for key, color in syn.items():
        for surface in ("background", "card"):
            checks.append((f"syntax.{key}/{surface}", color, s[surface], 3.0))
    failures, lowest = [], None
    for label, fg, bg, need in checks:
        ratio = contrast(fg, bg)
        if lowest is None or ratio - need < lowest[1] - lowest[2]:
            lowest = (label, ratio, need)
        if ratio < need:
            failures.append(f"{name}: {label} = {ratio:.2f} < {need}")
    print(f"[{name}] {len(checks)} 组对比度检查，最紧的一组 {lowest[0]} = {lowest[1]:.2f}（阈值 {lowest[2]}）")
    return failures


# ---------- 几何工具 ----------

def xy(radius: float, angle: float, cx: float = 0, cy: float = 0) -> str:
    """盘面以正上方为 0°，顺时针递增，与博客 Astrolabe.astro 同一约定。"""
    rad = math.radians(angle)
    return f"{cx + radius * math.sin(rad):.1f},{cy - radius * math.cos(rad):.1f}"


def star4(x: float, y: float, r: float) -> str:
    """内凹四芒星。"""
    return (f"M{x:.1f} {y - r:.1f}Q{x:.1f} {y:.1f} {x + r:.1f} {y:.1f}"
            f"Q{x:.1f} {y:.1f} {x:.1f} {y + r:.1f}Q{x:.1f} {y:.1f} {x - r:.1f} {y:.1f}"
            f"Q{x:.1f} {y:.1f} {x:.1f} {y - r:.1f}Z")


def snap_keyframes(name: str, steps: int, step_deg: float, hold: float) -> str:
    """磁吸式步进：每格先静止 hold 比例，再以轻微过冲的曲线咬死到下一格。"""
    seg = 100 / steps
    frames = []
    for i in range(steps):
        start, settle = i * seg, i * seg + seg * hold
        frames.append(f"{start:.3f}%{{transform:rotate({i * step_deg}deg)}}")
        frames.append(f"{settle:.3f}%{{transform:rotate({i * step_deg}deg);"
                      f"animation-timing-function:cubic-bezier(.65,0,.15,1.12)}}")
    frames.append(f"100%{{transform:rotate({steps * step_deg}deg)}}")
    return f"@keyframes {name}{{{''.join(frames)}}}"


# ---------- 星盘（博客单位，中心 0,0，外径约 334） ----------

def astrolabe(a: dict) -> str:
    k = a["k"]
    line, optic, faint = a["line"], a["optic"], a["faint"]
    strong, hair = round(0.58 * k, 3), round(0.22 * k, 3)
    # 两款都拼作 Meryu，同一面盘只刻一次：夜曲用星回，冰川用中天。
    lettering = "type-perihelion" if a["mode"] == "dark" else "type-culmination"

    fine, mid = "", ""
    for ang in range(0, 360, 2):
        if ang % 30 == 0:
            continue
        if ang % 10 == 0:
            mid += f"M{xy(305, ang)}L{xy(293, ang)}"
        else:
            fine += f"M{xy(305, ang)}L{xy(299.5, ang)}"

    tooth = 360 / 48
    gear = "M0,-216"
    ang = 0.0
    while ang < 359.999:
        m, e = ang + tooth / 2, ang + tooth
        gear += f"A216 216 0 0 1 {xy(216, m)}L{xy(208, m)}A208 208 0 0 1 {xy(208, e)}L{xy(216, e)}"
        ang = e

    pins = []
    for i in range(12):
        cardinal = i % 3 == 0
        d = "M-2.2 -305L2.2 -305L0 -283Z" if cardinal else "M-1.6 -305L1.6 -305L0 -289Z"
        dot = f'<circle cy="-298.5" r="1.45" fill="{optic}"/>' if cardinal else ""
        pins.append(f'<g transform="rotate({i * 30})"><path d="{d}" fill="{line}" '
                    f'opacity="{0.95 if cardinal else 0.72}"/>{dot}</g>')

    ears = []
    for ang in (0, 90, 180, 270):
        ears.append(
            f'<g transform="rotate({ang})" fill="none">'
            f'<path d="M-36 -315.5L-31 -321.5L-16 -321.5L-13 -315.5M13 -315.5L16 -321.5L31 -321.5L36 -315.5" '
            f'stroke="{line}" stroke-width="1.25" opacity="{0.86 * k:.2f}"/>'
            f'<path d="M-28 -318.5H-18M18 -318.5H28" stroke="{optic}" stroke-width="0.9" opacity="0.72"/></g>')

    degrees = "".join(
        f'<text y="-334" transform="rotate({i * 30})">{i * 30}</text>' for i in range(12))

    ecy, eo, ei = -20, 182, 166
    divs = "".join(f"M{xy(ei, i * 30, 0, ecy)}L{xy(eo, i * 30, 0, ecy)}" for i in range(12))
    pointers = []
    for ang, inward in ((36, True), (146, False), (214, False), (324, True)):
        d = "M-3 -166L0 -144L3 -166Z" if inward else "M-3 -182L0 -204L3 -182Z"
        pointers.append(f'<g transform="translate(0,{ecy}) rotate({ang})"><path d="{d}" fill="{line}" '
                        f'opacity="0.9"/><circle cy="{-174}" r="2" fill="{optic}"/></g>')

    # 盘心固定不随黄道环转动。点刻圈让出南侧 90°，徽章与字标之间留四分之一枚章宽。
    focus_arc = f"M{xy(112, 225)}A112 112 0 1 1 {xy(112, 135)}"

    return f'''<circle r="334" fill="url(#aura)"/>
    <circle r="310" fill="none" stroke="url(#bezel)" stroke-width="10.5" opacity="{0.55 * k:.2f}"/>
    <g fill="none" stroke="{line}">
      <circle r="315.5" stroke-width="1.6" stroke-opacity="{0.8 * k:.2f}"/>
      <circle r="305" stroke-width="1" stroke-opacity="{strong}"/>
      <circle r="292.5" stroke-width="0.65" stroke-opacity="{hair}" stroke-dasharray="1 4"/>
      <circle r="288" stroke-width="0.9" stroke-opacity="{strong}"/>
      <path d="{fine}" stroke-width="0.7" stroke-opacity="{hair + 0.08:.3f}"/>
      <path d="{mid}" stroke-width="1" stroke-opacity="{strong}"/>
    </g>
    {''.join(pins)}
    {''.join(ears)}
    <path d="M0 -306.2L3.6 -310.2L0 -314.2L-3.6 -310.2Z" fill="{optic}"/>
    <g class="deg" fill="{faint}" opacity="{0.75 * k:.2f}" text-anchor="middle" dominant-baseline="central">{degrees}</g>
    <g class="scan"><circle cy="-298.5" r="2.6" fill="{optic}"/>
      <circle cy="-298.5" r="7" fill="none" stroke="{optic}" stroke-width="0.8" opacity="0.55"/></g>
    <g fill="none" stroke="{line}">
      <circle r="262" stroke-width="0.6" stroke-opacity="{hair}"/>
      <circle r="238" stroke-width="0.6" stroke-opacity="{hair}" stroke-dasharray="2 6"/>
      <path class="gear" d="{gear}Z" stroke-width="0.8" stroke-opacity="{hair + 0.14:.3f}"/>
      <circle r="204" stroke-width="1" stroke-opacity="{strong}"/>
    </g>
    <g class="rete">
      <path d="M0 {ecy - eo}A{eo} {eo} 0 1 1 -0.01 {ecy - eo}ZM0 {ecy - ei}A{ei} {ei} 0 1 0 0.01 {ecy - ei}Z"
        fill="url(#band)" fill-rule="evenodd"/>
      <g fill="none" stroke="{line}" stroke-opacity="{strong}">
        <circle cy="{ecy}" r="{eo}" stroke-width="0.9"/>
        <circle cy="{ecy}" r="{ei}" stroke-width="0.7"/>
        <path d="{divs}" stroke-width="0.8"/>
      </g>
      {''.join(pointers)}
    </g>
    <circle r="138" fill="{a['base']}"/>
    <circle r="138" fill="url(#well)" stroke="{line}" stroke-width="1.1" stroke-opacity="{strong + 0.1:.3f}"/>
    <circle r="138" fill="url(#glint)"/>
    <g fill="none" stroke="{optic}" stroke-opacity="{0.4 * k:.2f}">
      <path d="{focus_arc}" stroke-width="0.6" stroke-dasharray="1 5"/>
      <circle r="61" stroke-width="0.7"/>
      <path d="M0 -128V-74M-128 0H-94M94 0H128" stroke-width="0.7"/>
    </g>
    <path d="{star4(-82, 0, 5)}{star4(82, 0, 5)}" fill="{optic}" opacity=".72"/>
    <g transform="scale(.8) translate(-64 -64)">{badge(a['mode'])}</g>
    <g transform="translate(-64.6 77) scale(.38)">{art(lettering, a['ink'], optic)}</g>'''


# ---------- Home 壁纸 ----------

def _moon_phases() -> str:
    """沿星盘下弧排列七相，盈月在左，亏月镜像；月面始终竖直。"""
    phases = []
    for step in range(-3, 4):
        position = xy(364, 180 - step * 7.5)
        if step == 0:
            phases.append(f'<g transform="translate({position})"><circle r="8"/>'
                          '<circle r="11.5" fill="none" opacity=".55"/></g>')
            continue
        # 明暗分界线是椭圆的半弧，上下弦时退化成直径。
        edge = ("A5.7 8 0 0 1 0 -8", "V-8", "A5.7 8 0 0 0 0 -8")[abs(step) - 1]
        mirror = 1 if step < 0 else -1
        phases.append(
            f'<g transform="translate({position}) scale({mirror} 1)">'
            '<circle r="8" fill="none" opacity=".75"/>'
            f'<path d="M0 -8A8 8 0 0 1 0 8{edge}Z" stroke="none"/></g>')
    return "".join(phases)


def home_svg(a: dict, g2_b64: str) -> str:
    W, H = 1920, 1080
    AX, AY, S = 1440, 215, 1.3           # 星盘中心与缩放：外圈刻度完整露出，下缘被 Home 淡出遮罩吃掉
    OX, OY, OS = 590, 285, 380           # G2 观星者：左上留白里仰望星盘
    k = a["k"]
    dark = a["mode"] == "dark"
    line, optic, ink = a["line"], a["optic"], a["ink"]

    # 月相所在的下弧从月面外侧起笔，不让日芒穿过明暗分界。
    rays = "".join(
        f"M{xy((380 if 160 <= ang <= 200 else 350) * S, ang, AX, AY)}"
        f"L{xy((1120 if ang % 15 == 0 else 900), ang, AX, AY)}"
        for ang in range(0, 360, 5))

    # 两条星轨把观星者和星盘连起来
    orbit_stars = []
    for r, angs in ((800, (238, 256, 284, 300)), (1060, (252, 270, 291))):
        for ang in angs:
            px, py = (float(v) for v in xy(r, ang, AX, AY).split(","))
            orbit_stars.append(
                f'<path class="tw" style="animation-delay:{(ang % 7) * 0.9:.1f}s" '
                f'd="{star4(px, py, 7 if ang % 2 == 0 else 5)}" fill="{optic}"/>')

    rng = random.Random(42)
    dust = []
    for _ in range(110):
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.62)
        dust.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rng.uniform(0.5, 1.5):.2f}" '
                    f'fill="{ink}" opacity="{rng.uniform(0.12, 0.5) * k:.2f}"/>')

    style = (
        ".gear{animation:gear 7s infinite}"
        "@keyframes gear{0%,80%{transform:rotate(0deg);animation-timing-function:cubic-bezier(.65,0,.15,1.12)}"
        "93%,100%{transform:rotate(-7.5deg)}}"
        ".scan{animation:scan 36s infinite}" + snap_keyframes("scan", 12, 30, 0.8) +
        ".rete{animation:rete 420s linear infinite}@keyframes rete{to{transform:rotate(360deg)}}"
        ".tw{animation:tw 8s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.35}50%{opacity:1}}"
        ".deg{font:10px ui-monospace,'JetBrains Mono',monospace;letter-spacing:.08em}"
        "@media (prefers-reduced-motion:reduce){.gear,.scan,.rete,.tw{animation:none}}"
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">
  <style>{style}</style>
  <defs>
    <radialGradient id="sky" gradientUnits="userSpaceOnUse" cx="{AX}" cy="{AY}" r="980">
      <stop offset="0" stop-color="{a['sky']}" stop-opacity="{a['sky_alpha']}"/>
      <stop offset="0.55" stop-color="{a['sky']}" stop-opacity="{a['sky_alpha'] * 0.35:.3f}"/>
      <stop offset="1" stop-color="{a['sky']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="warm" gradientUnits="userSpaceOnUse" cx="{OX}" cy="{OY + 20}" r="300">
      <stop offset="0" stop-color="{a['warm']}" stop-opacity="{0.13 if dark else 0.45}"/>
      <stop offset="1" stop-color="{a['warm']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="rayfade" gradientUnits="userSpaceOnUse" cx="{AX}" cy="{AY}" r="1120">
      <stop offset="0.5" stop-color="{line}" stop-opacity="{0.2 * k:.3f}"/>
      <stop offset="0.75" stop-color="{line}" stop-opacity="{0.07 * k:.3f}"/>
      <stop offset="1" stop-color="{line}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="aura">
      <stop offset="0" stop-color="{optic}" stop-opacity="{0.16 * k:.3f}"/>
      <stop offset="0.46" stop-color="{line}" stop-opacity="{0.07 * k:.3f}"/>
      <stop offset="1" stop-color="{line}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="bezel" x1="14%" y1="6%" x2="86%" y2="94%">
      <stop offset="0" stop-color="{optic}" stop-opacity="0.72"/>
      <stop offset="0.28" stop-color="{line}" stop-opacity="0.52"/>
      <stop offset="0.54" stop-color="{line}" stop-opacity="0.12"/>
      <stop offset="0.8" stop-color="{line}" stop-opacity="0.58"/>
      <stop offset="1" stop-color="{optic}" stop-opacity="0.46"/>
    </linearGradient>
    <linearGradient id="band" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{optic}" stop-opacity="{0.18 * k:.3f}"/>
      <stop offset="0.45" stop-color="{line}" stop-opacity="{0.12 * k:.3f}"/>
      <stop offset="1" stop-color="{line}" stop-opacity="{0.04 * k:.3f}"/>
    </linearGradient>
    <radialGradient id="well" cx="44%" cy="38%" r="64%">
      <stop offset="0" stop-color="{optic}" stop-opacity="{0.11 if dark else 0.06}"/>
      <stop offset="0.5" stop-color="{a['deep']}" stop-opacity="{0.55 if dark else 0.6}"/>
      <stop offset="1" stop-color="{a['deep']}" stop-opacity="{0.85 if dark else 0.8}"/>
    </radialGradient>
    <linearGradient id="glint" x1="8%" y1="0%" x2="72%" y2="88%">
      <stop offset="0" stop-color="{a['core']}" stop-opacity="{0.12 if dark else 0.6}"/>
      <stop offset="0.34" stop-color="{optic}" stop-opacity="0.06"/>
      <stop offset="0.56" stop-color="{a['core']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="beam" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{a['prism_a']}" stop-opacity="{0.2 * k:.3f}"/>
      <stop offset="0.05" stop-color="{a['prism_a']}" stop-opacity="{0.07 * k:.3f}"/>
      <stop offset="0.5" stop-color="{a['core']}" stop-opacity="{a['core_alpha']}"/>
      <stop offset="0.95" stop-color="{a['prism_b']}" stop-opacity="{0.07 * k:.3f}"/>
      <stop offset="1" stop-color="{a['prism_b']}" stop-opacity="{0.2 * k:.3f}"/>
    </linearGradient>
    <linearGradient id="beamfade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF"/>
      <stop offset="0.55" stop-color="#FFFFFF" stop-opacity="0.5"/>
      <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <mask id="beammask" maskContentUnits="objectBoundingBox">
      <rect width="1" height="1" fill="url(#beamfade)"/>
    </mask>
    <linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="{OX - OS * 0.38:.0f}" y1="{OY + OS * 0.42:.0f}"
      x2="{OX + OS * 0.38:.0f}" y2="{OY - OS * 0.42:.0f}">
      <stop offset="0" stop-color="{line}"/>
      <stop offset="0.58" stop-color="{line}"/>
      <stop offset="1" stop-color="{optic}"/>
    </linearGradient>
    <mask id="g2" maskUnits="userSpaceOnUse" x="{OX - OS / 2:.0f}" y="{OY - OS / 2:.0f}" width="{OS}" height="{OS}"
      style="mask-type:alpha">
      <image href="data:image/webp;base64,{g2_b64}" x="{OX - OS / 2:.0f}" y="{OY - OS / 2:.0f}" width="{OS}" height="{OS}"/>
    </mask>
  </defs>

  <rect width="{W}" height="{H}" fill="{a['base']}"/>
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  <rect width="{W}" height="{H}" fill="url(#warm)"/>
  {''.join(dust)}

  <path d="{rays}" stroke="url(#rayfade)" stroke-width="1" fill="none"/>
  <g fill="none" stroke="{line}">
    <circle cx="{AX}" cy="{AY}" r="800" stroke-width="1" stroke-opacity="{0.28 * k:.3f}" stroke-dasharray="1.5 9"/>
    <circle cx="{AX}" cy="{AY}" r="1060" stroke-width="0.8" stroke-opacity="{0.14 * k:.3f}"/>
    <circle cx="{AX}" cy="{AY}" r="1074" stroke-width="0.6" stroke-opacity="{0.2 * k:.3f}" stroke-dasharray="1 7"/>
  </g>
  {''.join(orbit_stars)}

  <g transform="translate(1180,-60) rotate(23.5)">
    <g mask="url(#beammask)">
      <rect x="-80" width="160" height="1500" fill="url(#beam)"/>
      <path d="M-80 0V1500M80 0V1500" stroke="{a['prism_a']}" stroke-width="1" stroke-opacity="{0.4 * k:.3f}"/>
      <rect x="120" width="34" height="1500" fill="url(#beam)" opacity="0.7"/>
    </g>
  </g>

  <g transform="translate({AX},{AY}) scale({S})">
    {astrolabe(a)}
    <g fill="{line}" stroke="{line}" stroke-width="1" opacity="{0.52 * k:.3f}">{_moon_phases()}</g>
  </g>

  <rect x="{OX - OS / 2:.0f}" y="{OY - OS / 2:.0f}" width="{OS}" height="{OS}" fill="url(#ink)" mask="url(#g2)"/>
</svg>
'''


# ---------- 阅读栏（无 viewBox，以像素锚定两侧，不随宽度拉伸） ----------

def column_svg(a: dict) -> str:
    k = a["arc_gain"]                   # 与对话区星盘弧同一提亮系数，白天白底上才看得见
    line, optic = a["line"], a["optic"]
    # 顶端 Art Deco 冠饰（竖针 + 菱形 + 双人字翼），下接渐显发丝线与稀疏四芒星；全部落在 3rem 留白内
    cap = f'''
    <path d="M16 4V13" stroke="{line}" stroke-opacity="{0.5 * k:.3f}" stroke-width="1"/>
    <path d="M16 15L19 20L16 25L13 20Z" fill="{optic}" fill-opacity="{0.75 * k:.3f}"/>
    <path d="M9 27L16 33L23 27M11.5 32L16 36L20.5 32" fill="none" stroke="{line}" stroke-opacity="{0.45 * k:.3f}"
      stroke-width="1"/>'''
    thread = '''
    <rect x="15.5" y="42" width="1" height="100%" fill="url(#thread)"/>
    <rect x="10" y="42" width="12" height="100%" fill="url(#stars)"/>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <defs>
    <linearGradient id="thread" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{line}" stop-opacity="0"/>
      <stop offset="0.08" stop-color="{line}" stop-opacity="{0.26 * k:.3f}"/>
      <stop offset="0.7" stop-color="{line}" stop-opacity="{0.18 * k:.3f}"/>
      <stop offset="0.95" stop-color="{line}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="stars" x="10" y="42" width="12" height="280" patternUnits="userSpaceOnUse">
      <path d="{star4(6, 200, 4)}" fill="{optic}" fill-opacity="{0.6 * k:.3f}"/>
      <circle cx="6" cy="60" r="1.1" fill="{line}" fill-opacity="{0.5 * k:.3f}"/>
    </pattern>
    <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0.7" stop-color="#FFFFFF"/>
      <stop offset="0.95" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <mask id="m"><rect width="100%" height="100%" fill="url(#fade)"/></mask>
  </defs>
  <g>{cap}<g mask="url(#m)">{thread}</g></g>
  <svg x="100%" width="1" height="100%" overflow="visible"><g transform="scale(-1,1)">{cap}<g mask="url(#m)">{thread}</g></g></svg>
</svg>
'''


# ---------- 对话区整面板：观测窗（无 viewBox，元素按像素钉在角落，任何比例都不裁） ----------

def chat_svg(a: dict) -> str:
    g = a["arc_gain"]                    # 白底上细线更易消失，对话区星盘弧单独提亮
    line, optic = a["line"], a["optic"]
    cx, cy, R = 40, -100, 380            # 星盘圆心在右上角外侧，只露出一段外圈弧，宽窗下不进入阅读栏

    # 圆心在视口右上方，只输出能落进观测窗的分划。窄窗再收掉次级刻度。
    fine, mid, pins = "", "", []
    for ang in range(180, 270, 2):
        rad = math.radians(ang)
        if cx + (R - 6) * math.sin(rad) > 2 or cy - (R - 6) * math.cos(rad) < -2:
            continue
        if ang % 30 == 0:
            pins.append(
                f'<g transform="rotate({ang})"><path d="M-2 -{R - 6}L2 -{R - 6}L0 -{R - 26}Z" fill="{line}" '
                f'fill-opacity="{0.5 * g:.3f}"/><circle cy="-{R - 13}" r="1.3" fill="{optic}" '
                f'fill-opacity="{min(1, 0.8 * g):.3f}"/></g>')
        elif ang % 10 == 0:
            mid += f"M{xy(R - 6, ang)}L{xy(R - 18, ang)}"
        else:
            fine += f"M{xy(R - 6, ang)}L{xy(R - 12, ang)}"
    stars = "".join(
        f'<path d="{star4(px, py, r)}" fill="{optic}" fill-opacity="{o * g:.3f}"/>'
        for px, py, r, o in ((-210, 110, 4, 0.5), (-120, 230, 3, 0.4), (-320, 40, 2.5, 0.35), (-260, 200, 2, 0.3)))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <style>@media (max-width:{2 * R}px){{.detail{{display:none}}.dial{{opacity:.55}}}}</style>
  <defs>
    <radialGradient id="vig" cx="0.5" cy="0.45" r="0.75">
      <stop offset="0.55" stop-color="{a['vignette']}" stop-opacity="0"/>
      <stop offset="1" stop-color="{a['vignette']}" stop-opacity="{a['vignette_alpha']}"/>
    </radialGradient>
    <radialGradient id="sky" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="760">
      <stop offset="0" stop-color="{a['sky']}" stop-opacity="{a['sky_alpha'] * 0.8:.3f}"/>
      <stop offset="0.6" stop-color="{a['sky']}" stop-opacity="{a['sky_alpha'] * 0.25:.3f}"/>
      <stop offset="1" stop-color="{a['sky']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="air" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{a['haze']}" stop-opacity="{a['haze_alpha']}"/>
      <stop offset="0.42" stop-color="{a['haze']}" stop-opacity="0"/>
      <stop offset="0.7" stop-color="{a['floor']}" stop-opacity="0"/>
      <stop offset="1" stop-color="{a['floor']}" stop-opacity="{a['floor_alpha']}"/>
    </linearGradient>
  </defs>
  <rect width="100%" height="100%" fill="url(#air)"/>
  <rect width="100%" height="100%" fill="url(#vig)"/>
  <svg x="100%" width="1" height="1" overflow="visible">
    <circle cx="{cx}" cy="{cy}" r="760" fill="url(#sky)"/>
    <g class="dial" transform="translate({cx},{cy})" fill="none" stroke="{line}">
      <circle r="{R}" stroke-width="5" stroke-opacity="{0.09 * g:.3f}"/>
      <circle r="{R + 7}" stroke-width="1" stroke-opacity="{0.34 * g:.3f}"/>
      <circle r="{R + 9.2}" stroke="{a['prism_a']}" stroke-width="0.6" stroke-opacity="{0.5 * g:.3f}"/>
      <circle r="{R - 6}" stroke-width="0.8" stroke-opacity="{0.26 * g:.3f}"/>
      <circle r="{R - 8.2}" stroke="{a['prism_b']}" stroke-width="0.5" stroke-opacity="{0.3 * g:.3f}"/>
      <path class="detail" d="{fine}" stroke-width="0.7" stroke-opacity="{0.2 * g:.3f}"/>
      <path d="{mid}" stroke-width="0.9" stroke-opacity="{0.3 * g:.3f}"/>
      <circle class="detail" r="{R - 48}" stroke-width="0.7" stroke-opacity="{0.16 * g:.3f}" stroke-dasharray="1 6"/>
      <circle class="detail" r="{R - 120}" stroke-width="0.6" stroke-opacity="{0.1 * g:.3f}"/>
      <g stroke="none">{''.join(pins)}</g>
    </g>
    <g class="detail">{stars}</g>
  </svg>
</svg>
'''


def main() -> None:
    failures = []
    for name, spec in MODES.items():
        failures += audit(name, spec)
    if failures:
        raise SystemExit("对比度不达标：\n" + "\n".join(failures))

    plugin_name = json.loads((ROOT / "plugin.json").read_bytes())["name"]
    g2_b64 = base64.b64encode(G2_MASK.read_bytes()).decode()
    for name, spec in MODES.items():
        theme = {
            "id": f"{plugin_name}-{name}",
            "label": LABELS[name],
            "mode": spec["mode"],
            "seeds": spec["seeds"],
            "syntax": spec["syntax"],
            "wallpapers": {
                "home": {"src": f"assets/home-{name}.svg", "rendering": "auto", "opacity": 1},
                "chat": {"src": f"assets/chat-{name}.svg", "rendering": "auto", "opacity": 1},
                "chatColumn": {"src": f"assets/column-{name}.svg", "rendering": "auto", "opacity": 1},
            },
        }
        out = ROOT / "themes" / f"{theme['id']}.json"
        out.write_text("// 由 scripts/build.py 派生，请勿手改\n" + json.dumps(theme, ensure_ascii=False, indent=4) + "\n",
                       encoding="utf-8", newline="\n")
        for stem, svg in ((f"home-{name}", home_svg(spec["art"], g2_b64)), (f"chat-{name}", chat_svg(spec["art"])),
                          (f"column-{name}", column_svg(spec["art"]))):
            path = ROOT / "assets" / f"{stem}.svg"
            path.write_text(svg, encoding="utf-8", newline="\n")
            size = path.stat().st_size
            assert size <= 512 * 1024, f"{path.name} 超过 512 KiB"
            print(f"  {path.name}: {size / 1024:.1f} KiB")
    (ROOT / "assets" / "logo.svg").write_text(badge("dark"), encoding="utf-8", newline="\n")
    print("构建完成")


if __name__ == "__main__":
    main()
