#!/usr/bin/env python3
"""从父仓共享色板派生 Meryu 古典天文图志风 Reveal.js 主题样式并执行对比度审计。

运行：uv run --no-project python slides/build.py
产物：slides/meryu.css（由本脚本单向派生，请勿手改）
"""

import math
import sys
import urllib.parse
from pathlib import Path

SLIDES_DIR = Path(__file__).resolve().parent
REPO_ROOT = SLIDES_DIR.parent
sys.path.insert(0, str(REPO_ROOT))

from scripts.palette import PALETTES, contrast, flatten


def _svg_uri(svg: str) -> str:
    return f'url("data:image/svg+xml,{urllib.parse.quote(svg)}")'


def _needle_star_path(cx: float, cy: float, ry: float, rx: float) -> str:
    """《蝶仪》与《星潮漏》同源的纤细内凹针芒路径（束腰 0.055，清透不肥厚）。"""
    qx = round(rx * 0.055, 2)
    qy = round(ry * 0.055, 2)
    return (
        f"M{cx} {cy - ry}"
        f"Q{cx + qx} {cy - qy} {cx + rx} {cy}"
        f"Q{cx + qx} {cy + qy} {cx} {cy + ry}"
        f"Q{cx - qx} {cy + qy} {cx - rx} {cy}"
        f"Q{cx - qx} {cy - qy} {cx} {cy - ry}Z"
    )


def _silk_edge(dark, gild, thread, light, palette):
    """正文纸边：上方掠过书脊的薄绢，极细经线聚散，右缘翻出一痕金色里衬。"""
    deep, sea, rose = ('#8489EC','#45EAF7','#F1AE8E') if dark else ('#A05ED7','#15BAAA','#EA8090') if palette == 'prism' else ('#6987CE','#33B6C8','#DF9361')
    return _svg_uri(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 260" fill="none">
    <defs><linearGradient id="g"><stop stop-color="{deep}" stop-opacity="0"/><stop offset=".52" stop-color="{deep}" stop-opacity=".14"/><stop offset=".86" stop-color="{sea}" stop-opacity=".26"/><stop offset="1" stop-color="{sea}" stop-opacity=".04"/></linearGradient>
    <linearGradient id="s"><stop stop-color="{thread}" stop-opacity="0"/><stop offset=".69" stop-color="{light}" stop-opacity=".65"/><stop offset="1" stop-color="{gild}" stop-opacity=".15"/></linearGradient></defs>
    <path d="M670 0C1070 0 1190 56 1392 33S1555 48 1600 200V0Z" fill="url(#g)"/>
    <path d="M1036 0C1256 44 1310 57 1430 25S1582 105 1600 248V0Z" fill="url(#g)"/>
    <path d="M1330 0Q1530 12 1600 153V0Z" fill="{deep}" opacity=".105"/>
    <path d="M1410 0Q1560 1 1600 145Q1565 11 1410 0" fill="{rose}" opacity=".35"/>
    <g stroke="url(#s)" stroke-width=".88"><path d="M670 0C1070 0 1190 56 1392 33S1555 48 1600 200"/><path d="M870 0C1090 1 1230 68 1410 28S1560 60 1600 220"/><path d="M1036 0C1256 44 1310 57 1430 25S1582 105 1600 248"/><path d="M815 0Q1232 66 1372 21T1600 117"/></g>
    <path stroke="{gild}" opacity=".75" d="M1297 0Q1544 0 1600 139"/><path fill="{gild}" d="M1434 17q85 23 126 67q-44-44-126-67"/>
    </svg>''')


def _heading_vernier_uri(
    main_stroke: str,
    silver: str,
    silver_soft: str,
    gold_pin: str,
    optic: str,
    dark: bool = True,
) -> str:
    """M06/M11 正文「叶签精修」(Chord Quilltip) 标题羽丝：闭合起收锋叶签主笔 + 纤细星蕊 + 冰青分叉短羽（零战术折角与直尺梳齿）。"""
    rail_op_start = "0.90" if dark else "0.84"
    rail_op_mid = "0.48" if dark else "0.42"
    sub_op = "0.58" if dark else "0.48"
    star = _needle_star_path(34.5, 6, 5.1, 3.2)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 16" preserveAspectRatio="xMinYMid slice" fill="none">'
        '<defs>'
        '<linearGradient id="hQuill" x1="16" y1="0" x2="1280" y2="0" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{gold_pin}" stop-opacity="{rail_op_start}"/>'
        f'<stop offset="0.16" stop-color="{silver}" stop-opacity="{rail_op_mid}"/>'
        f'<stop offset="0.58" stop-color="{main_stroke}" stop-opacity="0.20"/>'
        f'<stop offset="1" stop-color="{main_stroke}" stop-opacity="0"/></linearGradient>'
        '</defs>'
        f'<path fill="{gold_pin}" fill-opacity="{rail_op_start}" d="M0 10Q19 11.2 38 1.8Q26 10.1 9.5 10.5Z"/>'
        '<path fill="url(#hQuill)" d="M16 9.8Q32 6.5 68 7.7L1280 8.2L62 8.9Q35 8.3 16 9.8Z"/>'
        f'<path fill="{optic}" fill-opacity="{sub_op}" d="M38 10.8Q93 1 199 11.7Q108 4.5 38 10.8ZM42 11Q72 13.8 147 11.4Q88 15 42 11Z"/>'
        f'<path fill="{optic}" fill-opacity="0.92" d="{star}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _cover_lead_uri(
    main_stroke: str,
    silver: str,
    silver_soft: str,
    gold_pin: str,
    optic: str,
    dark: bool = True,
) -> str:
    """M03 扉页主副标题之间的叶签挑笔游丝（与正文标题同源收锋）。"""
    star = _needle_star_path(24.0, 5.6, 4.2, 2.7)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 16" fill="none">'
        '<defs>'
        '<linearGradient id="cQuill" x1="15" y1="0" x2="352" y2="0" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{gold_pin}" stop-opacity="0.90"/>'
        f'<stop offset="0.36" stop-color="{silver}" stop-opacity="0.52"/>'
        f'<stop offset="0.78" stop-color="{main_stroke}" stop-opacity="0.18"/>'
        f'<stop offset="1" stop-color="{main_stroke}" stop-opacity="0"/></linearGradient>'
        '</defs>'
        f'<path fill="{gold_pin}" fill-opacity="0.90" d="M0 9.6Q15 11.0 27.5 3.8Q21.5 9.4 9 9.8Z"/>'
        '<path fill="url(#cQuill)" d="M15 9.8Q30 6.6 62 7.7L352 8.2L56 8.9Q33 8.3 15 9.8Z"/>'
        f'<path fill="{silver_soft}" fill-opacity="0.46" d="M29 10.6Q48 9.0 116 11.1Q60 10.7 29 10.6Z"/>'
        f'<path fill="{optic}" fill-opacity="0.92" d="{star}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _footer_tip_uri(silver: str, accent: str, optic: str) -> str:
    """M02 页脚右端《星回》尾笔收锋：渐丰后挑尖的羽尾将视线送向斜体罗马页码（零梳齿刻度）。"""
    star = _needle_star_path(157.5, 5.8, 3.8, 2.5)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 164 14" fill="none">'
        '<defs>'
        '<linearGradient id="fTail" x1="8" y1="0" x2="152" y2="0" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{silver}" stop-opacity="0"/>'
        f'<stop offset="0.52" stop-color="{silver}" stop-opacity="0.34"/>'
        f'<stop offset="1" stop-color="{accent}" stop-opacity="0.82"/></linearGradient>'
        '</defs>'
        '<path fill="url(#fTail)" d="M8 8.8Q92 8.4 146 5.6Q134 9.0 96 9.1Z"/>'
        f'<path fill="{accent}" fill-opacity="0.86" d="M126 5.8Q142 5.9 153 3.4Q148 6.4 137 6.5Z"/>'
        f'<path fill="{optic}" fill-opacity="0.92" d="{star}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _toc_active_node_uri(silver: str, gold_pin: str, optic: str) -> str:
    """M04 目录激活章星核：断弧弦月轻拢纤细针芒。"""
    star = _needle_star_path(18, 18, 7.4, 4.6)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 36" fill="none" stroke-linecap="round">'
        f'<path d="M26.5 9.2A12.2 12.2 0 1 0 27.8 25.4" stroke="{gold_pin}" stroke-opacity="0.84" stroke-width="1.08"/>'
        f'<path d="M8.6 24.8A13.6 13.6 0 0 1 25.4 7.4" stroke="{silver}" stroke-opacity="0.46" stroke-width="0.78"/>'
        f'<path d="{star}" fill="{gold_pin}"/>'
        f'<circle cx="18" cy="18" r="1.4" fill="{optic}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _divider_uri(
    main_stroke: str,
    silver: str,
    silver_soft: str,
    gold_pin: str,
    optic: str,
) -> str:
    """原生 <hr> 潮汐羽桥分隔丝（承袭 dial/preview.py bridge 与 plume 的对向收锋曲线）。"""
    star = _needle_star_path(320, 10.6, 6.2, 4.2)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 22" fill="none" stroke-linecap="round">'
        '<defs>'
        '<linearGradient id="dQL" x1="24" y1="0" x2="304" y2="0" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{silver}" stop-opacity="0"/>'
        f'<stop offset="0.52" stop-color="{silver}" stop-opacity="0.42"/>'
        f'<stop offset="1" stop-color="{gold_pin}" stop-opacity="0.78"/></linearGradient>'
        '<linearGradient id="dQR" x1="616" y1="0" x2="336" y2="0" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{silver}" stop-opacity="0"/>'
        f'<stop offset="0.52" stop-color="{silver}" stop-opacity="0.42"/>'
        f'<stop offset="1" stop-color="{gold_pin}" stop-opacity="0.78"/></linearGradient>'
        '</defs>'
        '<path fill="url(#dQL)" d="M24 11Q196 10.1 286 10.2L305 11L286 11.8Q196 11.5 24 11Z"/>'
        '<path fill="url(#dQR)" d="M616 11Q444 10.1 354 10.2L335 11L354 11.8Q444 11.5 616 11Z"/>'
        f'<path stroke="{gold_pin}" stroke-opacity="0.74" stroke-width="0.9" d="M282 13.6Q308 13.6 320 5.6Q332 13.6 358 13.6M304 8.2Q320 18.6 336 8.2"/>'
        f'<path fill="{optic}" fill-opacity="0.62" d="M258 8.6Q278 9.2 292 10.6Q276 10.4 258 8.6ZM382 8.6Q362 9.2 348 10.6Q364 10.4 382 8.6Z"/>'
        f'<path fill="{gold_pin}" d="{star}"/>'
        f'<circle cx="320" cy="10.6" r="1.15" fill="{optic}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _bullet_star_uri(gold_pin: str, silver: str, optic: str) -> str:
    """一级无序列表项「翎签」(Chord Pinion) 羽瓣挑笔：有粗细呼吸的自然羽尖与露珠微光。"""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 14" fill="none">'
        f'<path fill="{gold_pin}" d="M2.2 11.6Q4.8 4.8 13.4 2.4Q8.2 6.2 6.6 9.8L10.8 7.8Q8.4 10.8 4.2 11.8Z"/>'
        f'<path fill="{optic}" fill-opacity="0.88" d="M8.4 5.2Q10.8 2.6 14.6 2.0Q12.2 4.6 8.4 5.2Z"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _bullet_seal_uri(seal: str) -> str:
    """警示卷叶与旧瓶颈栏内的朱砂翎签挑笔。"""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 14" fill="none">'
        f'<path fill="{seal}" fill-opacity="0.88" d="M2.2 11.6Q4.8 4.8 13.4 2.4Q8.2 6.2 6.6 9.8L10.6 8.0Q8.2 10.8 4.2 11.8Z"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _sub_bullet_uri(silver: str, optic: str) -> str:
    """二级嵌套列表项「羽茎」(Chord Quillstem) 轻弯短羽（取代旋转 45 度 CSS 小方框）。"""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 12 10" fill="none">'
        f'<path fill="{silver}" fill-opacity="0.82" d="M1.4 7.8Q4.6 3.2 10.4 3.4Q6.0 5.0 3.2 8.2Z"/>'
        f'<path fill="{optic}" fill-opacity="0.76" d="M5.2 4.6Q7.8 2.6 10.8 2.8Q8.4 4.4 5.2 4.6Z"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _duet_spine_uri(metal: str, cool: str, silver: str) -> str:
    """重点卷叶与命题边栏「双弦」(Chord Duet) 纵向交织丝弦（承袭 chord/spine.py SPINES['duet']）。"""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 12 220" preserveAspectRatio="none" fill="none">'
        '<defs>'
        '<linearGradient id="dsT" x1="0" y1="0" x2="0" y2="220" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{metal}" stop-opacity="0.16"/>'
        f'<stop offset="0.16" stop-color="{metal}" stop-opacity="0.88"/>'
        f'<stop offset="0.68" stop-color="{silver}" stop-opacity="0.54"/>'
        f'<stop offset="1" stop-color="{silver}" stop-opacity="0.06"/></linearGradient>'
        '</defs>'
        '<path fill="url(#dsT)" d="M2.6 2C2.6 54 4.8 72 3.1 112S2.4 178 2.9 218C3.7 178 4.4 142 4.6 112S4.0 54 3.9 2Z"/>'
        '<path stroke="url(#dsT)" stroke-width="0.82" d="M3.5 14C3.5 48 8.2 58 5.8 92S3.0 128 3.6 196"/>'
        f'<path fill="{cool}" fill-opacity="0.64" d="M5.4 48Q8.8 68 4.8 92Q9.8 70 5.4 48Z"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _orbit_halo_uri(gold_pin: str, silver: str, optic: str) -> str:
    """星轨步骤与纵向推演当前焦点环：安静的断弧弦月与单枚北极细星芒，不压中心罗马字。"""
    star = _needle_star_path(38.0, 11.5, 4.8, 3.1)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none" stroke-linecap="round">'
        f'<path d="M8.5 30.5A21.5 9.0 -23.5 1 1 39.5 17.5" stroke="{silver}" stroke-opacity="0.72" stroke-width="0.92"/>'
        f'<path d="M11.0 14.0A17.2 17.2 0 0 1 35.5 11.2" stroke="{gold_pin}" stroke-opacity="0.68" stroke-width="0.82"/>'
        f'<path d="{star}" fill="{gold_pin}"/>'
        f'<circle cx="38.0" cy="11.5" r="1.05" fill="{optic}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _takeaway_lead_uri(gold_pin: str, silver: str, optic: str) -> str:
    """底部收束批注签左端「弦月包星」（断弧弦月轻拥纤细针芒，告别折角箭头）。"""
    star = _needle_star_path(13.2, 12.0, 5.8, 3.8)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke-linecap="round">'
        f'<path d="M18.6 5.8A8.6 8.6 0 1 0 18.6 18.2" stroke="{gold_pin}" stroke-opacity="0.88" stroke-width="1.22"/>'
        f'<path d="M16.8 7.6A6.6 6.6 0 1 0 16.8 16.4" stroke="{silver}" stroke-opacity="0.46" stroke-width="0.75"/>'
        f'<path d="{star}" fill="{gold_pin}"/>'
        f'<circle cx="13.2" cy="12.0" r="1.15" fill="{optic}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _dial_arc_uri(main_stroke: str, silver: str, gold_pin: str, optic: str) -> str:
    """M21 历书大读数顶眉轻羽弦弧：单笔有粗细呼吸的偏心天球断弧与一枚天顶细星（拒绝汽车仪表盘式密齿表头）。"""
    star = _needle_star_path(110.0, 8.5, 5.4, 3.4)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 32" fill="none" stroke-linecap="round">'
        f'<path fill="{silver}" fill-opacity="0.54" d="M7 29Q88 -1 165 17Q90 2 7 29Z M89 12Q151 7 211 27Q148 9 89 12Z"/>'
        f'<path stroke="{gold_pin}" stroke-opacity="0.56" stroke-width="0.8" d="M52 23.5Q110 11.5 168 23.5"/>'
        f'<path fill="{optic}" fill-opacity="0.65" d="M74 16.2Q90 12.2 102 11.2Q88 14.2 74 16.2ZM146 16.2Q130 12.2 118 11.2Q132 14.2 146 16.2Z"/>'
        f'<circle cx="66" cy="18.2" r="1.1" fill="{silver}" fill-opacity="0.62"/>'
        f'<circle cx="154" cy="18.2" r="1.1" fill="{silver}" fill-opacity="0.62"/>'
        f'<path fill="{gold_pin}" d="{star}"/>'
        f'<circle cx="110" cy="8.5" r="1.1" fill="{optic}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _wakelet_rule_uri(silver: str, gold_pin: str, optic: str) -> str:
    """历书大读数与说明之间的「水痕」(Chord Wakelet) 轻托短笔。"""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 8" fill="none">'
        f'<path fill="{gold_pin}" fill-opacity="0.68" d="M6 4.5Q60 2.2 114 4.5Q60 4.2 6 4.5Z"/>'
        f'<path fill="{optic}" fill-opacity="0.58" d="M34 5.6Q60 4.4 86 5.6Q60 6.2 34 5.6Z"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _pluck_stroke_uri(gold_pin: str, optic: str, dark: bool = True) -> str:
    """Tern star-chart/pluck 挑弦波纹：金青双错峰变宽手绘弦（用于激活目录、当前步与焦点托底）。"""
    sky_op = "0.78" if dark else "0.72"
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 26 218 16" preserveAspectRatio="none" fill="none">'
        f'<path fill="{optic}" fill-opacity="{sky_op}" d="M4 35Q13 38.2 28 37.8C48 37.6 54 28.8 72 32.5S95 37.6 145 34C104 38.9 91 37.4 72 33.6S45 39.6 21 38.6Q10 38.4 4 35Z"/>'
        f'<path fill="{gold_pin}" d="M10 37.3C34 38 45 28.8 55 30.3C75 33.5 78 39 112 35.7Q164 31.5 213 36Q155 33 112 36.7C78 40.3 74 35.5 55.2 32.3C44 30.3 32 39.6 10 37.3Z"/>'
        f'<path fill="{gold_pin}" d="M38 36.6Q45 35.5 51 29.9Q49.2 36 38 36.6Z"/>'
        f'<path fill="{gold_pin}" d="M89 31.4Q99 33.8 121 32.2Q100 35.4 89 31.4Z"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _skim_stroke_uri(gold_pin: str, optic: str, dark: bool = True) -> str:
    """Tern star-chart/skim 掠水星芒：极轻水面星辉微溅收锋笔触（用于 M15 批注与 M27 图版题注）。"""
    main_op = "0.78" if dark else "0.74"
    sky_op = "0.84" if dark else "0.80"
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="200 1 432 18" preserveAspectRatio="xMidYMid meet" fill="none">'
        f'<path fill="{gold_pin}" fill-opacity="{main_op}" d="M201 14.8C286 15 321 12.6 377 11.2Q434 9.9 461 11.6Q417 10.5 378 12.2C329 13.6 277 15.7 201 14.8Z"/>'
        f'<path fill="{optic}" fill-opacity="{sky_op}" d="M470 9.6C413 8.4 393 15.4 459 15.5C474 15.7 495 14.5 505 13C493 16.4 432 18.2 419 14.4C408 11.2 439 8.3 470 9.6Z"/>'
        f'<path fill="{gold_pin}" d="M463 12.7C469 11.2 475 4.6 485 3C482 5.5 481 8.4 474 10.2Q477.7 8 480 5.8C475.9 7 471 13.3 463 12.7Z"/>'
        f'<path fill="{optic}" d="M464 12.9Q456 6.2 445 4.2Q458 3.9 464 12.9Z"/>'
        f'<path fill="{gold_pin}" d="M436 13Q460 11.1 466 12.5C524 7 536 11 568 12.4Q601 13.9 630 11C578 18 541 9.6 510 11C481 11.5 475 14.9 436 13Z"/>'
        f'<path fill="{optic}" d="M487 6.9Q494 4.9 499 5.3Q493 7.6 487 6.9Z"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _lilt_tail_uri(gold_pin: str, optic: str, dark: bool = True) -> str:
    """Tern chord/lilt 垂尾丝：自上渐丰、末梢微折收锋（用于 M24 代码槽左缘护住行号栏）。"""
    mid_op = "0.68" if dark else "0.60"
    end_op = "0.22" if dark else "0.20"
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 220" preserveAspectRatio="none" fill="none">'
        '<defs>'
        '<linearGradient id="liltTail" x2="0" y2="1">'
        f'<stop stop-color="{gold_pin}" stop-opacity="0"/>'
        f'<stop offset=".80" stop-color="{gold_pin}" stop-opacity="{mid_op}"/>'
        f'<stop offset="1" stop-color="{optic}" stop-opacity="{end_op}"/>'
        '</linearGradient>'
        '</defs>'
        '<path fill="url(#liltTail)" d="M30 0C25 104 32 146 29 189Q28 207 0 220Q29 208 30 189C33 145 26 101 30 0M29 144Q28 190 21 198Q27 193 29 144"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _math_brace_uri(side: str, silver: str, silver_soft: str, gold_pin: str) -> str:
    """M25 公式左右纯粹书法起收锋弯月括弧（腰部微丰、两端收尖至 0，无多余机械刻度与菱块）。"""
    if side == "left":
        main = "M22 4C5.5 20 5.5 76 22 92C8.2 75 8.2 21 22 4Z"
        sub = "M23.5 18C12.8 30 12.8 66 23.5 78C14.4 65.5 14.4 30.5 23.5 18Z"
    else:
        main = "M6 4C22.5 20 22.5 76 6 92C19.8 75 19.8 21 6 4Z"
        sub = "M4.5 18C15.2 30 15.2 66 4.5 78C13.6 65.5 13.6 30.5 4.5 18Z"
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 96" fill="none">'
        '<defs>'
        '<linearGradient id="mbC" x1="0" y1="4" x2="0" y2="92" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{silver}" stop-opacity="0.32"/>'
        f'<stop offset="0.5" stop-color="{gold_pin}" stop-opacity="0.90"/>'
        f'<stop offset="1" stop-color="{silver}" stop-opacity="0.32"/></linearGradient>'
        '</defs>'
        f'<path fill="url(#mbC)" d="{main}"/>'
        f'<path fill="{silver_soft}" fill-opacity="0.36" d="{sub}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _vernier_tip_uri(metal: str, glint: str) -> str:
    """M22 星历游标尺末端精密游标读数针（带 23.5° 微斜光针与双星瞳，彻底告别进度条滑块）。"""
    star = _needle_star_path(10.0, 10.0, 5.2, 3.2)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="none" stroke-linecap="round">'
        f'<path d="M12.6 2.4L7.4 17.6" stroke="{metal}" stroke-opacity="0.72" stroke-width="0.95"/>'
        f'<circle cx="10" cy="10" r="6.2" stroke="{metal}" stroke-opacity="0.46" stroke-width="0.75" stroke-dasharray="6 3"/>'
        f'<path fill="{metal}" d="{star}"/>'
        f'<circle cx="10" cy="10" r="1.15" fill="{glint}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _star_pip_uri(color: str, core: str) -> str:
    """微签、书签与图例共用的 12x12 纤细内凹四芒星点（取代旋转 45 度 CSS 小方框）。"""
    star = _needle_star_path(6.0, 6.0, 5.0, 3.4)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 12 12" fill="none">'
        f'<path fill="{color}" d="{star}"/>'
        f'<circle cx="6" cy="6" r="0.95" fill="{core}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _quote_flourish_uri(gold_pin: str, silver: str, optic: str) -> str:
    """M14 观星引文左侧 -23.5° 棱镜色散光柱（暖金主轴与冰青副轴微错位，两端收尖消隐）。"""
    star = _needle_star_path(20.0, 22.0, 6.2, 3.4)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 96" fill="none" stroke-linecap="round">'
        '<defs>'
        '<linearGradient id="qBeamG" x1="30" y1="4" x2="8" y2="92" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{gold_pin}" stop-opacity="0"/>'
        f'<stop offset="0.28" stop-color="{gold_pin}" stop-opacity="0.88"/>'
        f'<stop offset="0.72" stop-color="{silver}" stop-opacity="0.45"/>'
        f'<stop offset="1" stop-color="{silver}" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="qBeamO" x1="33" y1="8" x2="12" y2="88" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{optic}" stop-opacity="0"/>'
        f'<stop offset="0.34" stop-color="{optic}" stop-opacity="0.72"/>'
        f'<stop offset="1" stop-color="{optic}" stop-opacity="0"/></linearGradient>'
        '</defs>'
        '<path fill="url(#qBeamG)" d="M29.4 4L20.8 22.8L9.6 92L19.0 21.6Z"/>'
        '<path stroke="url(#qBeamO)" stroke-width="0.85" d="M32.4 9L13.2 86"/>'
        f'<path d="M12.5 27.6A9.8 9.8 0 0 1 27.6 15.8" stroke="{silver}" stroke-width="0.75" stroke-opacity="0.52"/>'
        f'<path d="{star}" fill="{gold_pin}"/>'
        f'<circle cx="20.0" cy="22.0" r="1.15" fill="{optic}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _quote_horizon_uri(silver: str, gold_pin: str, optic: str) -> str:
    """M14 观星引文底部地平弧与偏心切轨星结（由正文自然过渡到右对齐出处）。"""
    star = _needle_star_path(472.0, 15.0, 5.2, 3.2)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 30" preserveAspectRatio="xMaxYMid slice" fill="none" stroke-linecap="round">'
        '<defs>'
        '<linearGradient id="qHor" x1="40" y1="0" x2="672" y2="0" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{silver}" stop-opacity="0"/>'
        f'<stop offset="0.38" stop-color="{silver}" stop-opacity="0.32"/>'
        f'<stop offset="0.70" stop-color="{gold_pin}" stop-opacity="0.76"/>'
        f'<stop offset="1" stop-color="{silver}" stop-opacity="0.18"/></linearGradient>'
        '</defs>'
        '<path fill="url(#qHor)" d="M40 15.2Q280 14.2 472 14.5L672 15.0L472 15.5Q280 15.4 40 15.2Z"/>'
        f'<ellipse cx="472" cy="15" rx="54" ry="8.5" transform="rotate(-8 472 15)" stroke="{silver}" stroke-opacity="0.38" stroke-width="0.78" stroke-dasharray="18 5 3 5"/>'
        f'<path d="M432 19.6Q472 9.4 516 14.8" stroke="{optic}" stroke-opacity="0.54" stroke-width="0.82"/>'
        f'<path d="{star}" fill="{gold_pin}"/>'
        f'<circle cx="472" cy="15" r="1.1" fill="{optic}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _plaque_arc_uri(metal: str, cool: str, silver: str, broken: bool = False) -> str:
    """M13 重点卷叶大曲率天球掠角弧（局部窥见宏大星轨尺度；常规为完整分度弧+切线，警示态在切点断裂错位）。"""
    ticks = []
    cx, cy, r = 162.0, 134.0, 150.0
    angles = range(178, 224, 5) if not broken else [182, 188, 194, 210, 218]
    for deg in angles:
        rad = math.radians(deg)
        length = 6.2 if deg % 10 == 0 else 3.2
        x0 = cx + r * math.cos(rad)
        y0 = cy + r * math.sin(rad)
        x1 = cx + (r - length) * math.cos(rad)
        y1 = cy + (r - length) * math.sin(rad)
        ticks.append(f"M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}")
    star = _needle_star_path(36.5, 53.0, 5.2, 3.2)
    if not broken:
        arcs = (
            f'<path d="M13.5 154A150 150 0 0 1 78 10.5" stroke="url(#pArcM)" stroke-width="1.25"/>'
            f'<path d="M21.5 150A142 142 0 0 1 82 18" stroke="{silver}" stroke-opacity="0.34" stroke-width="0.75"/>'
            f'<path d="M36.5 53L182 53" stroke="url(#pTan)" stroke-width="0.9"/>'
            f'<path fill="{cool}" fill-opacity="0.72" d="M36.5 53Q70 50.6 124 53Q72 53.6 36.5 53Z"/>'
            f'<path fill="{metal}" d="{star}"/>'
            f'<circle cx="36.5" cy="53" r="1.15" fill="{cool}"/>'
        )
    else:
        arcs = (
            f'<path d="M13.5 154A150 150 0 0 1 22.8 76" stroke="url(#pArcM)" stroke-width="1.25"/>'
            f'<path d="M32.5 55A150 150 0 0 1 78 10.5" stroke="url(#pArcM)" stroke-width="1.15" stroke-dasharray="12 4 3 4"/>'
            f'<path d="M17 72L33 60M20 80L37 68" stroke="{metal}" stroke-opacity="0.78" stroke-width="0.95"/>'
            f'<path d="M40 53L144 53" stroke="{metal}" stroke-opacity="0.36" stroke-width="0.85" stroke-dasharray="8 4 2 4"/>'
            f'<path fill="{metal}" d="{star}"/>'
        )
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 192 162" fill="none" stroke-linecap="round">'
        '<defs>'
        '<linearGradient id="pArcM" x1="14" y1="154" x2="76" y2="10" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{silver}" stop-opacity="0"/>'
        f'<stop offset="0.32" stop-color="{metal}" stop-opacity="0.62"/>'
        f'<stop offset="0.72" stop-color="{metal}" stop-opacity="0.92"/>'
        f'<stop offset="1" stop-color="{metal}" stop-opacity="0.16"/></linearGradient>'
        '<linearGradient id="pTan" x1="36" y1="53" x2="182" y2="53" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{metal}" stop-opacity="0.78"/>'
        f'<stop offset="0.45" stop-color="{cool}" stop-opacity="0.42"/>'
        f'<stop offset="1" stop-color="{cool}" stop-opacity="0"/></linearGradient>'
        '</defs>'
        f'<path d="{"".join(ticks)}" stroke="{metal}" stroke-opacity="0.54" stroke-width="0.78"/>'
        f'{arcs}'
        '</svg>'
    )
    return _svg_uri(svg)


def _takeaway_horizon_uri(silver: str, gold_pin: str, optic: str) -> str:
    """M15 底部收束批注：极缓上拱天球地平双弧与左端偏心定标星结（零方盒与直线底框）。"""
    star = _needle_star_path(18.0, 12.0, 6.2, 4.0)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 24" preserveAspectRatio="xMinYMid slice" fill="none" stroke-linecap="round">'
        '<defs>'
        '<linearGradient id="tkArc" x1="18" y1="0" x2="920" y2="0" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{gold_pin}" stop-opacity="0.94"/>'
        f'<stop offset="0.22" stop-color="{optic}" stop-opacity="0.66"/>'
        f'<stop offset="0.58" stop-color="{silver}" stop-opacity="0.30"/>'
        f'<stop offset="1" stop-color="{silver}" stop-opacity="0"/></linearGradient>'
        '<radialGradient id="tkGlow" cx="18" cy="12" r="22" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{gold_pin}" stop-opacity="0.26"/>'
        f'<stop offset="1" stop-color="{gold_pin}" stop-opacity="0"/></radialGradient>'
        '</defs>'
        '<circle cx="18" cy="12" r="22" fill="url(#tkGlow)"/>'
        '<path fill="url(#tkArc)" d="M18 12.4Q260 4.4 640 9.6L920 13.8Q620 10.6 258 6.0Q102 8.2 18 12.4Z"/>'
        f'<path d="M26 14.6Q270 8.2 660 12.6" stroke="{silver}" stroke-opacity="0.34" stroke-width="0.72" stroke-dasharray="10 6 2 6"/>'
        f'<path d="M10.8 18.6A9.8 9.8 0 0 1 25.4 5.6" stroke="{gold_pin}" stroke-opacity="0.72" stroke-width="0.92"/>'
        f'<path d="{star}" fill="{gold_pin}"/>'
        f'<circle cx="18" cy="12" r="1.2" fill="{optic}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _diptych_rule_uri(color: str, cool: str, silver: str, prior: bool = False) -> str:
    """M18 双联对照两翼标题下轨：左翼朱砂点断阻滞轨 vs 右翼暖金冰青双轨收锋掠线。"""
    if prior:
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 14" preserveAspectRatio="xMinYMid slice" fill="none" stroke-linecap="round">'
            f'<path d="M0 7.5H136" stroke="{color}" stroke-opacity="0.74" stroke-width="1.15"/>'
            f'<path d="M144 3.5L136 11.5M150 3.5L142 11.5" stroke="{color}" stroke-opacity="0.78" stroke-width="0.92"/>'
            f'<path d="M158 7.5H340" stroke="{color}" stroke-opacity="0.34" stroke-width="0.88" stroke-dasharray="6 5 2 5"/>'
            f'<circle cx="2.5" cy="7.5" r="2.0" stroke="{color}" stroke-opacity="0.82" stroke-width="0.9"/>'
            '</svg>'
        )
    else:
        star = _needle_star_path(12.0, 7.0, 4.8, 3.0)
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 18" preserveAspectRatio="xMinYMid meet" fill="none" stroke-linecap="round">'
            '<defs>'
            '<linearGradient id="dpOurs" x1="180" y1="0" x2="412" y2="0" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{color}" stop-opacity="0.72"/>'
            f'<stop offset="0.48" stop-color="{cool}" stop-opacity="0.44"/>'
            f'<stop offset="1" stop-color="{silver}" stop-opacity="0"/></linearGradient>'
            '</defs>'
            '<g transform="translate(10 -24)">'
            f'<path fill="{cool}" fill-opacity="0.74" d="M4 35Q13 38.2 28 37.8C48 37.6 54 28.8 72 32.5S95 37.6 145 34C104 38.9 91 37.4 72 33.6S45 39.6 21 38.6Q10 38.4 4 35Z"/>'
            f'<path fill="{color}" d="M10 37.3C34 38 45 28.8 55 30.3C75 33.5 78 39 112 35.7Q164 31.5 213 36Q155 33 112 36.7C78 40.3 74 35.5 55.2 32.3C44 30.3 32 39.6 10 37.3Z"/>'
            f'<path fill="{color}" d="M38 36.6Q45 35.5 51 29.9Q49.2 36 38 36.6Z"/>'
            f'<path fill="{color}" d="M89 31.4Q99 33.8 121 32.2Q100 35.4 89 31.4Z"/>'
            '</g>'
            '<path fill="url(#dpOurs)" d="M196 11.4Q286 9.4 412 11.6Q294 11.4 196 12.2Z"/>'
            f'<path d="{star}" fill="{color}"/>'
            f'<circle cx="12" cy="7" r="1.05" fill="{cool}"/>'
            '</svg>'
        )
    return _svg_uri(svg)


def _diptych_axis_uri(main_stroke: str, silver: str, gold_pin: str, optic: str, seal: str) -> str:
    """M18 双联对照 23.5° 斜倾子午枢纽：左半虚断朱砂弧 vs 右半实线暖金分度弧，一轴分两界。"""
    ticks = []
    cx, cy, r = 28.0, 120.0, 16.5
    for deg in range(-68, 72, 16):
        rad = math.radians(deg)
        x0 = cx + r * math.cos(rad)
        y0 = cy + r * math.sin(rad)
        x1 = cx + (r - 3.0) * math.cos(rad)
        y1 = cy + (r - 3.0) * math.sin(rad)
        ticks.append(f"M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}")
    star = _needle_star_path(28.0, 120.0, 7.0, 4.2)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 56 240" fill="none" stroke-linecap="round">'
        '<defs>'
        '<linearGradient id="dxTilt" x1="48" y1="8" x2="8" y2="232" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{silver}" stop-opacity="0"/>'
        f'<stop offset="0.24" stop-color="{silver}" stop-opacity="0.44"/>'
        f'<stop offset="0.5" stop-color="{gold_pin}" stop-opacity="0.88"/>'
        f'<stop offset="0.76" stop-color="{silver}" stop-opacity="0.44"/>'
        f'<stop offset="1" stop-color="{silver}" stop-opacity="0"/></linearGradient>'
        '</defs>'
        '<path stroke="url(#dxTilt)" stroke-width="1.0" d="M47 10L9 230"/>'
        f'<path d="M28 103.5A16.5 16.5 0 0 1 28 136.5" stroke="{gold_pin}" stroke-opacity="0.86" stroke-width="1.15"/>'
        f'<path d="M28 107.2A12.8 12.8 0 0 1 28 132.8" stroke="{optic}" stroke-opacity="0.48" stroke-width="0.72"/>'
        f'<path d="{"".join(ticks)}" stroke="{gold_pin}" stroke-opacity="0.62" stroke-width="0.72"/>'
        f'<path d="M25.5 103.8A16.5 16.5 0 0 0 25.5 136.2" stroke="{seal}" stroke-opacity="0.58" stroke-width="1.0" stroke-dasharray="4 4"/>'
        f'<path fill="{gold_pin}" d="{star}"/>'
        f'<circle cx="28" cy="120" r="1.25" fill="{optic}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _theorem_head_uri(gold_pin: str, silver: str, optic: str) -> str:
    """M19 命题匣顶部铜版星历夹眉（精细双折台阶与中央双菱星结，左右敞开留白）。"""
    star = _needle_star_path(360.0, 9.0, 5.0, 3.2)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 18" preserveAspectRatio="xMidYMid slice" fill="none" stroke-linecap="round">'
        '<defs>'
        '<linearGradient id="thH" x1="0" y1="0" x2="752" y2="0" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{gold_pin}" stop-opacity="0.88"/>'
        f'<stop offset="0.48" stop-color="{gold_pin}" stop-opacity="0.72"/>'
        f'<stop offset="0.82" stop-color="{silver}" stop-opacity="0.34"/>'
        f'<stop offset="1" stop-color="{silver}" stop-opacity="0"/></linearGradient>'
        '</defs>'
        '<path stroke="url(#thH)" stroke-width="1.0" d="M0 10H328L338 5.5H382L392 10H752"/>'
        f'<path d="M12 13.5H324M396 13.5H680" stroke="{silver}" stroke-opacity="0.28" stroke-width="0.7"/>'
        f'<path d="M350 9L360 3.5L370 9L360 14.5Z" stroke="{gold_pin}" stroke-opacity="0.62" stroke-width="0.78"/>'
        f'<path fill="{gold_pin}" d="{star}"/>'
        f'<circle cx="360" cy="9" r="1.05" fill="{optic}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _theorem_foot_uri(gold_pin: str, silver: str, optic: str) -> str:
    """M19 命题匣底部星座收束底轨与右下古典同心虚环 Q.E.D. 星印。"""
    star = _needle_star_path(894.0, 14.0, 6.2, 4.0)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 28" preserveAspectRatio="xMaxYMid slice" fill="none" stroke-linecap="round">'
        '<defs>'
        '<linearGradient id="thF" x1="0" y1="0" x2="876" y2="0" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{gold_pin}" stop-opacity="0.74"/>'
        f'<stop offset="0.42" stop-color="{silver}" stop-opacity="0.34"/>'
        f'<stop offset="0.86" stop-color="{gold_pin}" stop-opacity="0.62"/>'
        f'<stop offset="1" stop-color="{gold_pin}" stop-opacity="0.88"/></linearGradient>'
        '</defs>'
        '<path stroke="url(#thF)" stroke-width="0.95" d="M0 14H876"/>'
        f'<path d="M742 14L774 8.5L812 16.5L848 11.5L876 14" stroke="{optic}" stroke-opacity="0.46" stroke-width="0.78"/>'
        f'<circle cx="774" cy="8.5" r="1.6" fill="{gold_pin}" fill-opacity="0.82"/>'
        f'<circle cx="812" cy="16.5" r="1.4" stroke="{optic}" stroke-opacity="0.82" stroke-width="0.8"/>'
        f'<circle cx="848" cy="11.5" r="1.5" fill="{silver}" fill-opacity="0.78"/>'
        f'<circle cx="894" cy="14" r="10.2" stroke="{gold_pin}" stroke-opacity="0.54" stroke-width="0.78" stroke-dasharray="5 3"/>'
        f'<path fill="{gold_pin}" d="{star}"/>'
        f'<circle cx="894" cy="14" r="1.15" fill="{optic}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _focus_rail_uri(
    main_stroke: str,
    silver: str,
    silver_soft: str,
    gold_pin: str,
    optic: str,
) -> str:
    """M07 聚焦页静态回退羽桥游丝。"""
    star = _needle_star_path(320.0, 8.5, 5.8, 3.8)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 18" fill="none">'
        '<defs>'
        '<linearGradient id="fRail" x1="28" y1="0" x2="612" y2="0" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{main_stroke}" stop-opacity="0"/>'
        f'<stop offset="0.22" stop-color="{silver}" stop-opacity="0.42"/>'
        f'<stop offset="0.5" stop-color="{gold_pin}" stop-opacity="0.78"/>'
        f'<stop offset="0.78" stop-color="{silver}" stop-opacity="0.42"/>'
        f'<stop offset="1" stop-color="{main_stroke}" stop-opacity="0"/></linearGradient>'
        '</defs>'
        '<path fill="url(#fRail)" d="M28 8.5Q190 7.6 302 8.0L312 8.5L302 9.0Q190 8.9 28 8.5ZM612 8.5Q450 7.6 338 8.0L328 8.5L338 9.0Q450 8.9 612 8.5Z"/>'
        f'<path stroke="{gold_pin}" stroke-opacity="0.68" stroke-width="0.85" d="M304 6.2Q320 15.6 336 6.2"/>'
        f'<path fill="{gold_pin}" d="{star}"/>'
        f'<circle cx="320" cy="8.5" r="1.15" fill="{optic}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _focus_backdrop_uri(silver: str, gold_pin: str, optic: str, dark: bool = True) -> str:
    """M07 聚焦页星穹观星镜场：暗夜看星云反光，白昼按「彩绣」画法（浅蓝淡金白绣骨架 + 仅在星坠迎光处局部淡染，大面直接露出底白）。"""
    star_top = _needle_star_path(540.0, 60.0, 6.2, 4.0)
    star_bot = _needle_star_path(540.0, 620.0, 5.4, 3.5)
    if dark:
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 680" fill="none" stroke-linecap="round">'
            '<defs>'
            '<radialGradient id="fLens" cx="540" cy="340" r="360" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{gold_pin}" stop-opacity="0.14"/>'
            '<stop offset="0.42" stop-color="#4c2f4b" stop-opacity="0.18"/>'
            f'<stop offset="0.72" stop-color="{optic}" stop-opacity="0.045"/>'
            f'<stop offset="1" stop-color="{optic}" stop-opacity="0"/></radialGradient>'
            '</defs>'
            '<ellipse cx="540" cy="340" rx="440" ry="270" fill="url(#fLens)"/>'
            f'<path d="M168 204A414 414 0 0 1 912 204M896 480A414 414 0 0 1 184 480" stroke="{silver}" stroke-opacity="0.26" stroke-width="1.05"/>'
            f'<path d="M232 164A366 366 0 0 1 848 164M838 518A366 366 0 0 1 242 518" stroke="{gold_pin}" stroke-opacity="0.20" stroke-width="0.82" stroke-dasharray="2.4 6"/>'
            f'<ellipse cx="540" cy="340" rx="426" ry="142" transform="rotate(-23.5 540 340)" stroke="{gold_pin}" stroke-opacity="0.20" stroke-width="0.92" stroke-dasharray="12 6 2 6"/>'
            f'<line x1="540" y1="6" x2="540" y2="52" stroke="{gold_pin}" stroke-opacity="0.48" stroke-width="0.9"/>'
            f'<path fill="{optic}" fill-opacity="0.82" d="{star_top}"/>'
            f'<line x1="540" y1="628" x2="540" y2="674" stroke="{silver}" stroke-opacity="0.42" stroke-width="0.9"/>'
            f'<path fill="{gold_pin}" fill-opacity="0.72" d="{star_bot}"/>'
            '</svg>'
        )
    else:
        # 白昼彩绣（破镜像聚散版）：上弧湖青偏左舒展、下弧杏金偏右轻收，随风错位聚散；中央文字区 100% 留纯净底白
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 680" fill="none" stroke-linecap="round">'
            '<defs>'
            '<radialGradient id="fDayMistTop" cx="468" cy="102" r="252" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="#56C2CE" stop-opacity="0.42"/>'
            '<stop offset="0.44" stop-color="#7BA7D8" stop-opacity="0.26"/>'
            '<stop offset="0.74" stop-color="#C5B6E8" stop-opacity="0.12"/>'
            '<stop offset="1" stop-color="#91A8CF" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="fDayDawnBot" cx="614" cy="580" r="244" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="#FFCA7C" stop-opacity="0.52"/>'
            '<stop offset="0.44" stop-color="#FFDFB0" stop-opacity="0.26"/>'
            '<stop offset="0.76" stop-color="#78C2CE" stop-opacity="0.12"/>'
            '<stop offset="1" stop-color="#FFEED9" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="fDayBandA" x1="146" y1="138" x2="862" y2="178" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="#7BA7D8" stop-opacity="0"/>'
            '<stop offset="0.24" stop-color="#6EB0DC" stop-opacity="0.34"/>'
            '<stop offset="0.50" stop-color="#52C0CA" stop-opacity="0.36"/>'
            '<stop offset="0.78" stop-color="#C2B2E8" stop-opacity="0.20"/>'
            '<stop offset="1" stop-color="#91A8CF" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="fDayBandB" x1="224" y1="538" x2="932" y2="486" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="#7BA7D8" stop-opacity="0"/>'
            '<stop offset="0.24" stop-color="#7EA6D6" stop-opacity="0.22"/>'
            '<stop offset="0.54" stop-color="#FFC87A" stop-opacity="0.42"/>'
            '<stop offset="0.78" stop-color="#56C0CA" stop-opacity="0.32"/>'
            '<stop offset="1" stop-color="#91A8CF" stop-opacity="0"/></linearGradient>'
            '</defs>'
            # 破镜像非对称局部彩染：上弧湖青偏左铺展，下弧杏金偏右轻收，中央文字区完全留白
            '<ellipse cx="468" cy="104" rx="284" ry="86" fill="url(#fDayMistTop)"/>'
            '<ellipse cx="614" cy="578" rx="276" ry="84" fill="url(#fDayDawnBot)"/>'
            '<path fill="url(#fDayBandA)" d="M144 214Q334 86 520 108Q702 104 866 178Q682 132 492 136Q318 134 144 214Z"/>'
            '<path fill="url(#fDayBandB)" d="M936 464Q748 594 562 570Q382 574 222 504Q404 548 592 544Q762 546 936 464Z"/>'
            # 错位聚散白绣游丝骨架：主丝收锋左右错落，不再机械 180 度镜像
            '<path fill="#3E74A6" fill-opacity="0.58" d="M158 206Q336 102 522 103Q338 112 158 206ZM924 472Q748 578 564 576Q744 567 924 472Z"/>'
            '<path fill="#CC8E3E" fill-opacity="0.62" d="M566 106Q726 112 872 184Q718 120 566 106ZM516 574Q356 566 212 496Q364 558 516 574Z"/>'
            '<path d="M168 204A414 414 0 0 1 498 105M596 108A414 414 0 0 1 884 186M908 470A414 414 0 0 1 584 575M484 572A414 414 0 0 1 212 494" stroke="#6186A8" stroke-opacity="0.72" stroke-width="1.05"/>'
            '<path d="M196 186A388 388 0 0 1 492 122M888 490A388 388 0 0 1 588 558" stroke="#7897B4" stroke-opacity="0.46" stroke-width="0.78"/>'
            '<path d="M224 168A366 366 0 0 1 812 154M856 510A366 366 0 0 1 278 528" stroke="#B18552" stroke-opacity="0.60" stroke-width="0.92" stroke-dasharray="1.6 5.2"/>'
            '<ellipse cx="540" cy="340" rx="426" ry="142" transform="rotate(-23.5 540 340)" stroke="#6B8AA8" stroke-opacity="0.40" stroke-width="0.88" stroke-dasharray="10 6 1.5 6"/>'
            '<line x1="540" y1="6" x2="540" y2="52" stroke="#AD7C45" stroke-opacity="0.78" stroke-width="0.96"/>'
            f'<path fill="#1E7898" fill-opacity="0.96" d="{star_top}"/>'
            '<line x1="540" y1="628" x2="540" y2="674" stroke="#6186A8" stroke-opacity="0.74" stroke-width="0.96"/>'
            f'<path fill="#D88A30" fill-opacity="0.96" d="{star_bot}"/>'
            '<circle cx="298" cy="152" r="2.3" fill="#D88A30" fill-opacity="0.88"/>'
            '<circle cx="348" cy="136" r="1.4" fill="#3E74A6" fill-opacity="0.72"/>'
            '<circle cx="782" cy="526" r="2.3" fill="#2A84A4" fill-opacity="0.86"/>'
            '<circle cx="732" cy="544" r="1.4" fill="#D88A30" fill-opacity="0.74"/>'
            '</svg>'
        )
    return _svg_uri(svg)


def _quadrant_reticle_uri(main_stroke: str, silver: str, gold_pin: str, optic: str) -> str:
    """M20 古典星图志坐标天区（承袭 butterfly.svg 掠天大圆弧与局部黄铜分度断弧，彻底告别战斗机雷达准星盘）。"""
    arc_ticks = []
    cx, cy, r_arc = 340.0, 174.0, 146.0
    for deg in range(-72, 28, 6):
        rad = math.radians(deg)
        length = 7.6 if deg % 18 == 0 else 3.6
        x0 = cx + r_arc * math.cos(rad)
        y0 = cy + r_arc * math.sin(rad)
        x1 = cx + (r_arc - length) * math.cos(rad)
        y1 = cy + (r_arc - length) * math.sin(rad)
        arc_ticks.append(f"M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}")
    star = _needle_star_path(340.0, 174.0, 5.2, 3.4)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 348" preserveAspectRatio="xMidYMid meet" fill="none" stroke-linecap="round">'
        '<defs>'
        '<linearGradient id="qH" x1="24" y1="174" x2="656" y2="174" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{silver}" stop-opacity="0"/>'
        f'<stop offset="0.14" stop-color="{silver}" stop-opacity="0.38"/>'
        f'<stop offset="0.5" stop-color="{gold_pin}" stop-opacity="0.56"/>'
        f'<stop offset="0.88" stop-color="{silver}" stop-opacity="0.42"/>'
        f'<stop offset="1" stop-color="{gold_pin}" stop-opacity="0.72"/></linearGradient>'
        '<linearGradient id="qV" x1="340" y1="336" x2="340" y2="14" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{silver}" stop-opacity="0"/>'
        f'<stop offset="0.18" stop-color="{silver}" stop-opacity="0.38"/>'
        f'<stop offset="0.5" stop-color="{gold_pin}" stop-opacity="0.56"/>'
        f'<stop offset="0.86" stop-color="{silver}" stop-opacity="0.42"/>'
        f'<stop offset="1" stop-color="{gold_pin}" stop-opacity="0.72"/></linearGradient>'
        '</defs>'
        f'<path d="M104 302Q338 258 594 74M168 68Q334 218 568 282" stroke="{silver}" stroke-opacity="0.26" stroke-width="0.88" stroke-dasharray="10 6 1.5 6"/>'
        f'<path d="M385.1 35.1A146 146 0 0 1 469.2 242.5" stroke="{gold_pin}" stroke-opacity="0.42" stroke-width="1.05"/>'
        f'<path d="M381.4 47.6A133 133 0 0 1 458.0 235.6" stroke="{silver}" stroke-opacity="0.24" stroke-width="0.72"/>'
        f'<path d="{"".join(arc_ticks)}" stroke="{gold_pin}" stroke-opacity="0.42" stroke-width="0.78"/>'
        f'<path d="M294.9 312.9A146 146 0 0 1 206.4 115.2" stroke="{silver}" stroke-opacity="0.20" stroke-width="0.8" stroke-dasharray="2 6"/>'
        '<path d="M26 174H652" stroke="url(#qH)" stroke-width="1.7"/>'
        '<path d="M340 332V18" stroke="url(#qV)" stroke-width="1.7"/>'
        f'<path d="M645 170.8Q650 174 655 174Q650 174 645 177.2" stroke="{gold_pin}" stroke-opacity="0.78" stroke-width="0.95"/>'
        f'<path d="M336.8 25Q340 20 340 15Q340 20 343.2 25" stroke="{gold_pin}" stroke-opacity="0.78" stroke-width="0.95"/>'
        f'<path fill="{gold_pin}" fill-opacity="0.72" d="{star}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _quadrant_star_uri(gold_pin: str, silver: str, optic: str) -> str:
    """四象限星图当前方案（.is-ours）主星：弦月断弧轻拢修长四芒星（无准星十字架）。"""
    star = _needle_star_path(16, 16, 10.6, 6.8)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" fill="none" stroke-linecap="round">'
        f'<path d="M23.6 8.2A10.8 10.8 0 1 0 24.4 22.8" stroke="{gold_pin}" stroke-opacity="0.82" stroke-width="1.05"/>'
        f'<path d="M7.4 22.2A12.2 12.2 0 0 1 22.4 6.6" stroke="{silver}" stroke-opacity="0.54" stroke-width="0.78"/>'
        f'<path d="{star}" fill="{gold_pin}"/>'
        f'<circle cx="16" cy="16" r="1.5" fill="{optic}"/>'
        '</svg>'
    )
    return _svg_uri(svg)


def _mode_tokens(mode: str, palette='ivory') -> dict:
    p = PALETTES[mode]
    v, syn, eff = p["vars"], p["syntax"], p["effects"]
    dark = mode == "dark"

    if dark:
        # 夜色（Meryu Nocturne）：对齐 palette.json，以温润午夜靛蓝取代死黑
        viewport = v["chrome"]
        paper = "#0D1628"
        canvas_bg = (
            "radial-gradient(900px 560px at 86% 10%, rgba(198, 187, 255, 0.075), rgba(69, 234, 247, 0.04) 42%, transparent 72%), "
            "radial-gradient(740px 480px at 12% 94%, rgba(226, 178, 104, 0.045), transparent 65%), "
            "linear-gradient(135deg, #0A1120 0%, #0F1B31 55%, #0B1324 100%)"
        )
        cover_bg = (
            "radial-gradient(880px 540px at 78% 26%, rgba(69, 234, 247, 0.12), rgba(40, 61, 96, 0.08) 46%, transparent 76%), "
            "radial-gradient(700px 460px at 62% 58%, rgba(131, 83, 51, 0.15), rgba(76, 47, 75, 0.15) 46%, transparent 76%), "
            "radial-gradient(640px 440px at 14% 88%, rgba(76, 47, 75, 0.18), rgba(226, 178, 104, 0.05) 48%, transparent 72%), "
            "linear-gradient(135deg, #070D1B 0%, #0D182D 54%, #091224 100%)"
        )
        section_bg = (
            "radial-gradient(760px 480px at 88% 18%, rgba(69, 234, 247, 0.10), rgba(76, 47, 75, 0.11) 48%, transparent 76%), "
            "radial-gradient(600px 400px at 72% 88%, rgba(131, 83, 51, 0.12), transparent 68%), "
            "linear-gradient(135deg, #091020 0%, #0E1A30 58%, #0A1224 100%)"
        )
        focus_bg = (
            "radial-gradient(840px 520px at 50% 48%, rgba(131, 83, 51, 0.12), rgba(76, 47, 75, 0.16) 44%, transparent 74%), "
            "radial-gradient(960px 560px at 84% 12%, rgba(69, 234, 247, 0.085), transparent 66%), "
            "radial-gradient(110% 100% at 50% 50%, transparent 52%, rgba(3, 6, 14, 0.56) 100%), "
            "linear-gradient(135deg, #080E1C 0%, #0E192E 54%, #080E1C 100%)"
        )
        colophon_bg = (
            "radial-gradient(820px 460px at 50% 86%, rgba(131, 83, 51, 0.20), rgba(76, 47, 75, 0.18) 46%, transparent 76%), "
            "radial-gradient(720px 440px at 82% 16%, rgba(69, 234, 247, 0.08), transparent 64%), "
            "linear-gradient(180deg, #080E1C 0%, #0D172B 58%, #091121 100%)"
        )
        vesper = {
            "thread": "#465E82",
            "gold": "#B88C54",
            "goldHi": "#D9AE70",
            "airA": "#835333",
            "airB": "#4c2f4b",
            "orbA": "#c89e64",
            "orbB": "#2d456c",
            "mist": "#466080",
            "peak": "#8298af",
            "opacity": "0.48",
            "orbOp": "0.52",
            "peakOp": "0.42",
            "airOp": "0.28",
            "dayCloudOp": "0",
        }
        sky_tint = "#45EAF7"
        dream_mist = "#4c2f4b"
        specular = "rgba(200, 242, 250, 0.28)"
        aurora_op_a = "0.24"
        aurora_op_b = "0.10"
        wing_wash_a = "0.06"
        wing_wash_b = "0.04"
        astro_ribbon_a = "0.05"
        astro_ribbon_b = "0.04"
        wing_mist = "radial-gradient(520px circle at 14% 84%, rgba(131, 83, 51, 0.14), rgba(76, 47, 75, 0.14) 48%, transparent 74%)"
        wing_num_shadow = "0 2px 24px rgba(4, 10, 28, 0.28)"
        wing_seam_hi = "rgba(200, 242, 250, 0.18)"
        ink = v["ink"]
        ink_soft = "#C3D0E4"
        ink_faint = v["inkFaint"]
        etch_main = "#9AB2D4"
        silver = "#CBE2F1"
        silver_soft = "#86A4BC"
        gold_pin = v["line"]
        gold_hi = "#F5DDA9"
        dream = v["lavender"]
        rim_hi = "rgba(200, 242, 250, 0.16)"
        shadow_soft = "rgba(2, 6, 18, 0.56)"
        plate_glaze = "linear-gradient(180deg, rgba(19, 32, 58, 0.28) 0%, rgba(12, 21, 39, 0.10) 36%, rgba(8, 14, 27, 0.18) 100%)"
        plate_rim = "inset 0 1px 0 rgba(203, 226, 241, 0.06), inset 0 -1px 0 rgba(2, 6, 16, 0.36)"
        toc_slip_bg = "linear-gradient(100deg, rgba(20, 34, 61, 0.84) 0%, rgba(17, 29, 53, 0.52) 64%, transparent 100%)"
        toc_slip_shadow = "inset 0 1px 0 rgba(200, 242, 250, 0.14), inset 2px 0 0 rgba(226, 178, 104, 0.85), 0 12px 28px -18px rgba(2, 6, 18, 0.72)"
        plaque_bg = "linear-gradient(155deg, rgba(21, 35, 62, 0.88), rgba(16, 27, 49, 0.92))"
        plaque_flat = "#132038"
        plaque_outer = "rgba(226, 178, 104, 0.36)"
        plaque_inner = "rgba(184, 212, 232, 0.18)"
        plaque_shadow = "0 14px 34px -16px rgba(2, 6, 16, 0.70), inset 0 1px 0 rgba(235, 203, 148, 0.11)"
        stage_shadow = "0 24px 64px -20px rgba(2, 6, 18, 0.82), 0 0 0 1px rgba(226, 178, 104, 0.18)"
        well_bg = v["well"]
        row_band = "linear-gradient(90deg, rgba(226, 178, 104, 0.14), rgba(69, 234, 247, 0.07) 48%, transparent 98%)"
        row_flat = flatten("#E2B26824", paper)
        prior_flat = flatten(v["badBg"] + "B8", paper)
        callout_flat = flatten(dream + "12", paper)
        sub_plate_flat = flatten(well_bg + "85", paper)
        backup_ref_flat = flatten(v["optic"] + "17", paper)

        # 夜色章节左翼：深邃午夜靛丝绒阶梯 + 月光冰青/淡紫薄纱翻页内衬
        wing_bg = "#080F1E"
        wing_bg_mid = "#0E1B33"
        wing_bg_end = "#162849"
        wing_glow = "rgba(198, 187, 255, 0.14)"
        wing_ring = "rgba(226, 178, 104, 0.28)"
        wing_num = "#F2D7A4"
        wing_seam_a = v["line"]
        wing_seam_b = "#CBE2F1"
        lining_a = "rgba(111, 227, 236, 0.17)"
        lining_b = "rgba(198, 187, 255, 0.14)"
        lining_edge = "#9FE0E7"
        wing_folio_gold = v["line"]
        wing_folio_ink = "#D8EAFA"
        wing_folio_guide = "#8EABC9"
        wing_folio_optic = v["opticPale"]

        folio_gold = v["line"]
        folio_ink = "#D2E5F4"
        folio_guide = "#8EABC9"
        folio_optic = v["opticPale"]
        astrolabe_color = v["line"]
        astrolabe_opacity = "0.94"
    else:
        # 昼色（Meryu Glacier · 彩绣版）：对齐 stellar-light studio.md 与 mist.py C 稿
        # 先用浅蓝/银灰/淡金写出白绣骨架，再只在迎光与遮叠处稀薄淡染；大面直接露出纯净底白，不铺整面渐变、不画连续白亮边
        viewport = v["shell"]
        paper = v["paper"]
        canvas_bg = (
            "radial-gradient(780px 440px at 94% 4%, rgba(112, 186, 222, 0.20), rgba(188, 176, 232, 0.10) 48%, transparent 74%), "
            "radial-gradient(600px 360px at 6% 96%, rgba(255, 210, 146, 0.22), transparent 68%), "
            f"{paper}"
        )
        cover_bg = (
            "radial-gradient(720px 460px at 86% 20%, rgba(86, 194, 212, 0.24), rgba(120, 166, 218, 0.16) 44%, transparent 72%), "
            "radial-gradient(560px 380px at 76% 66%, rgba(192, 176, 234, 0.18), rgba(255, 208, 140, 0.16) 46%, transparent 74%), "
            "radial-gradient(520px 280px at 14% 90%, rgba(255, 206, 134, 0.30), rgba(255, 228, 190, 0.12) 48%, transparent 66%), "
            f"{paper}"
        )
        section_bg = (
            "radial-gradient(680px 420px at 90% 12%, rgba(102, 186, 218, 0.24), rgba(188, 176, 232, 0.14) 48%, transparent 74%), "
            "radial-gradient(560px 340px at 84% 88%, rgba(255, 208, 138, 0.30), transparent 70%), "
            f"{paper}"
        )
        focus_bg = paper
        colophon_bg = (
            "radial-gradient(840px 360px at 50% 96%, rgba(86, 192, 206, 0.34), rgba(126, 168, 218, 0.20) 48%, transparent 76%), "
            "radial-gradient(620px 260px at 48% 80%, rgba(255, 208, 136, 0.38), rgba(202, 184, 236, 0.14) 50%, transparent 70%), "
            f"{paper}"
        )
        vesper = {
            "thread": "#4874A0",
            "gold": "#C27E34",
            "goldHi": "#DE8E28",
            "airA": "#FFCC7A",
            "airB": "#FFBFA6",
            "orbA": "#D88930",
            "orbB": "#54B2D8",
            "mist": "#52BAC4",
            "peak": "#FFFFFF",
            "opacity": "0.90",
            "orbOp": "0.84",
            "peakOp": "0.86",
            "airOp": "0.56",
            "dayCloudOp": "0.84",
        }
        sky_tint = "#52C0CE"
        dream_mist = "#A69CE0"
        specular = "transparent"
        aurora_op_a = "0.42"
        aurora_op_b = "0.26"
        wing_wash_a = "0.26"
        wing_wash_b = "0.20"
        astro_ribbon_a = "0.30"
        astro_ribbon_b = "0.28"
        wing_mist = (
            "radial-gradient(580px 440px at 14% 16%, rgba(86, 190, 218, 0.44), rgba(118, 164, 218, 0.30) 48%, transparent 78%), "
            "radial-gradient(460px 340px at 36% 46%, rgba(255, 208, 136, 0.48), rgba(196, 180, 236, 0.24) 50%, transparent 76%), "
            "radial-gradient(460px 360px at 40% 80%, rgba(92, 178, 208, 0.28), transparent 72%)"
        )
        wing_num_shadow = "none"
        wing_seam_hi = "transparent"
        ink = v["ink"]
        ink_soft = v["inkSoft"]
        ink_faint = v["inkFaint"]
        etch_main = "#265394"
        silver = "#4C7396"
        silver_soft = "#6D8EAC"
        gold_pin = "#A86122"
        gold_hi = "#C2752E"
        dream = v["lavender"]
        rim_hi = "rgba(120, 151, 180, 0.22)"
        shadow_soft = "rgba(26, 62, 108, 0.08)"
        plate_glaze = "linear-gradient(180deg, rgba(255, 255, 255, 0.56) 0%, rgba(244, 248, 252, 0.18) 100%)"
        plate_rim = "inset 0 1px 0 rgba(120, 151, 180, 0.14), inset 0 -1px 0 rgba(120, 151, 180, 0.09)"
        toc_slip_bg = "linear-gradient(96deg, rgba(84, 194, 204, 0.20) 0%, rgba(124, 168, 218, 0.12) 34%, rgba(255, 212, 148, 0.08) 58%, transparent 82%)"
        toc_slip_shadow = "inset 2px 0 0 rgba(204, 132, 48, 0.86)"
        plaque_bg = "linear-gradient(165deg, rgba(255, 255, 255, 0.84), rgba(244, 248, 252, 0.90))"
        plaque_flat = flatten(eff["glass"], v["paper"])
        plaque_outer = "rgba(88, 126, 158, 0.26)"
        plaque_inner = "rgba(168, 97, 34, 0.20)"
        plaque_shadow = "0 10px 24px -18px rgba(24, 66, 114, 0.10), 0 1px 2px rgba(24, 66, 114, 0.04)"
        stage_shadow = "0 20px 52px -18px rgba(22, 58, 102, 0.14), 0 2px 8px rgba(22, 58, 102, 0.05), 0 0 0 1px rgba(120, 151, 180, 0.20)"
        well_bg = "#EDF4FA"
        row_band = "linear-gradient(90deg, rgba(121, 197, 197, 0.14), rgba(145, 168, 207, 0.08) 48%, transparent 98%)"
        row_flat = flatten("#79C5C524", paper)
        prior_flat = flatten(v["badBg"] + "B8", paper)
        callout_flat = flatten(dream + "12", paper)
        sub_plate_flat = flatten(well_bg + "85", paper)
        backup_ref_flat = flatten(v["optic"] + "17", paper)

        # 方案 1 · 彩绣章节左翼：上中部多层湖青/晴空蓝/杏金晨光与梦痕紫彩染拉出鲜活画幅，左下底缘自然消融露出纯净底白
        wing_bg = "#D6EAF7"
        wing_bg_mid = "#E5F1FA"
        wing_bg_end = paper
        wing_glow = "rgba(116, 174, 222, 0.28)"
        wing_ring = "rgba(62, 106, 148, 0.58)"
        wing_num = "#1B3D78"
        wing_seam_a = "#BD7A30"
        wing_seam_b = "#487AA4"
        lining_a = "rgba(104, 176, 218, 0.36)"
        lining_b = "rgba(86, 196, 206, 0.32)"
        lining_edge = "#487AA4"
        wing_folio_gold = "#A86122"
        wing_folio_ink = "#3D628E"
        wing_folio_guide = "#4B6D94"
        wing_folio_optic = "#087582"

        # 昼色纸面上的《星野博物志》彩绣四色线刻：温润淡金 + 清澈浅蓝钴墨 + 银灰蓝 + 湖青
        folio_gold = "#A86122"
        folio_ink = "#345E91"
        folio_guide = "#5876A0"
        folio_optic = "#087582"
        astrolabe_color = "#4A7298"
        astrolabe_opacity = "0.84"

    if not dark:
        paper, ink, ink_soft, etch_main, gold_pin, sky, glow = {
            'ivory':   ('#FBFBF5','#122745','#2C4161','#224E91','#945720','#D7F0F1','#FBEDD6'),
            'glacier': ('#F5F9FE','#122347','#2B4267','#1E3FA8','#865017','#CBE2FA','#E4F6F4'),
            'prism':   ('#F9F9FF','#251E48','#383858','#613B8E','#9A4A37','#B9EFEA','#EBE0FC'),
        }[palette]
        ink_faint, silver = '#475D78', '#486C91'
    ribbon = _silk_edge(dark, gold_pin, silver, v['optic'], palette)
    canvas_bg = (ribbon + ' right top / 100% auto no-repeat, ' + (
        'radial-gradient(ellipse at 98% 0%, #183C4F, transparent 38%), radial-gradient(ellipse at 5% 110%, #292642, transparent 50%), #0C172A' if dark else
        f'radial-gradient(ellipse at 96% 0%, {sky}, transparent 38%), radial-gradient(ellipse at 0% 95%, {glow}, transparent 35%), '+paper))

    return {
        "mode": mode,
        "label": "Meryu Nocturne" if dark else "Meryu Glacier",
        "viewport": viewport,
        "shell": v["shell"],
        "chrome": v["chrome"],
        "paper": paper,
        "canvasBg": canvas_bg,
        "coverBg": cover_bg,
        "sectionBg": section_bg,
        "focusBg": focus_bg,
        "colophonBg": colophon_bg,
        "vesper": vesper,
        "skyTint": sky_tint,
        "dreamMist": dream_mist,
        "specular": specular,
        "auroraOpA": aurora_op_a,
        "auroraOpB": aurora_op_b,
        "wingWashA": wing_wash_a,
        "wingWashB": wing_wash_b,
        "astroRibbonA": astro_ribbon_a,
        "astroRibbonB": astro_ribbon_b,
        "wingMist": wing_mist,
        "wingNumShadow": wing_num_shadow,
        "wingSeamHi": wing_seam_hi,
        "stageShadow": stage_shadow,
        "card": plaque_flat,
        "plaqueBg": plaque_bg,
        "plaqueFlat": plaque_flat,
        "plaqueOuter": plaque_outer,
        "plaqueInner": plaque_inner,
        "plaqueShadow": plaque_shadow,
        "well": well_bg,
        "rule": v["rule"],
        "ink": ink,
        "inkSoft": ink_soft,
        "inkFaint": ink_faint,
        "etchMain": etch_main,
        "silver": silver,
        "silverSoft": silver_soft,
        "goldPin": gold_pin,
        "goldHi": gold_hi,
        "dream": dream,
        "rimHi": rim_hi,
        "shadowSoft": shadow_soft,
        "plateGlaze": plate_glaze,
        "plateRim": plate_rim,
        "tocSlipBg": toc_slip_bg,
        "tocSlipShadow": toc_slip_shadow,
        "dim": v["dim"],
        "line": etch_main if not dark else v["line"],
        "primaryInk": v["primaryInk"],
        "optic": v["optic"],
        "opticInk": v["opticInk"],
        "beam": v["beam"],
        "mint": v["mint"],
        "seal": v["seal"],
        "okBg": v["okBg"],
        "badBg": v["badBg"],
        "prismA": v["prismA"],
        "prismB": v["prismB"],
        "seam": eff["seam"],
        "selection": eff["selection"],
        "rowBand": row_band,
        "rowFlat": row_flat,
        "priorFlat": prior_flat,
        "calloutFlat": callout_flat,
        "subPlateFlat": sub_plate_flat,
        "backupRefFlat": backup_ref_flat,
        "astrolabeColor": astrolabe_color,
        "astrolabeOpacity": astrolabe_opacity,
        "wingBg": wing_bg,
        "wingBgMid": wing_bg_mid,
        "wingBgEnd": wing_bg_end,
        "wingGlow": wing_glow,
        "wingRing": wing_ring,
        "wingNum": wing_num,
        "wingSeamA": wing_seam_a,
        "wingSeamB": wing_seam_b,
        "liningA": lining_a,
        "liningB": lining_b,
        "liningEdge": lining_edge,
        "wingFolioGold": wing_folio_gold,
        "wingFolioInk": wing_folio_ink,
        "wingFolioGuide": wing_folio_guide,
        "wingFolioOptic": wing_folio_optic,
        "folioGold": folio_gold,
        "folioInk": folio_ink,
        "folioGuide": folio_guide,
        "folioOptic": folio_optic,
        "headingRuleUri": _heading_vernier_uri(etch_main, silver, silver_soft, gold_pin, v["optic"], dark),
        "coverLeadUri": _cover_lead_uri(etch_main, silver, silver_soft, gold_pin, v["optic"], dark),
        "footerTipUri": _footer_tip_uri(silver_soft, gold_pin, v["optic"]),
        "footerTipAppUri": _footer_tip_uri(silver_soft, v["opticInk"], v["optic"]),
        "tocActiveUri": _toc_active_node_uri(silver, gold_pin, v["optic"]),
        "hrUri": _divider_uri(etch_main, silver, silver_soft, gold_pin, v["optic"]),
        "bulletUri": _bullet_star_uri(gold_pin, silver, v["optic"]),
        "bulletSealUri": _bullet_seal_uri(v["seal"]),
        "subBulletUri": _sub_bullet_uri(silver, v["optic"]),
        "duetGoldUri": _duet_spine_uri(gold_pin, v["optic"], silver),
        "duetSealUri": _duet_spine_uri(v["seal"], v["seal"], silver_soft),
        "plaqueArcGoldUri": _plaque_arc_uri(gold_pin, v["optic"], silver, broken=False),
        "plaqueArcSealUri": _plaque_arc_uri(v["seal"], v["seal"], silver_soft, broken=True),
        "orbitHaloUri": _orbit_halo_uri(gold_pin, silver, v["optic"]),
        "takeawayLeadUri": _takeaway_lead_uri(gold_pin, silver, v["optic"]),
        "takeawayHorizonUri": _takeaway_horizon_uri(silver, gold_pin, v["optic"]),
        "dialArcUri": _dial_arc_uri(etch_main, silver, gold_pin, v["optic"]),
        "wakeletUri": _wakelet_rule_uri(silver, gold_pin, v["optic"]),
        "pluckUri": _pluck_stroke_uri(gold_pin, v["optic"], dark),
        "skimUri": _skim_stroke_uri(gold_pin, v["optic"], dark),
        "liltTailUri": _lilt_tail_uri(gold_pin, v["optic"], dark),
        "mathBraceLeftUri": _math_brace_uri("left", silver, silver_soft, gold_pin),
        "mathBraceRightUri": _math_brace_uri("right", silver, silver_soft, gold_pin),
        "vernierTipGoldUri": _vernier_tip_uri(gold_pin, v["optic"]),
        "vernierTipSilverUri": _vernier_tip_uri(silver, silver_soft),
        "vernierTipSealUri": _vernier_tip_uri(v["seal"], v["seal"]),
        "quoteUri": _quote_flourish_uri(gold_pin, silver, v["optic"]),
        "quoteHorizonUri": _quote_horizon_uri(silver, gold_pin, v["optic"]),
        "diptychAxisUri": _diptych_axis_uri(etch_main, silver, gold_pin, v["optic"], v["seal"]),
        "diptychPriorRuleUri": _diptych_rule_uri(v["seal"], v["seal"], silver_soft, prior=True),
        "diptychOursRuleUri": _diptych_rule_uri(gold_pin, v["optic"], silver, prior=False),
        "theoremHeadUri": _theorem_head_uri(gold_pin, silver, v["optic"]),
        "theoremFootUri": _theorem_foot_uri(gold_pin, silver, v["optic"]),
        "focusRailUri": _focus_rail_uri(etch_main, silver, silver_soft, gold_pin, v["optic"]),
        "focusBackdropUri": _focus_backdrop_uri(silver, gold_pin, v["optic"], dark),
        "pipGoldUri": _star_pip_uri(gold_pin, v["optic"]),
        "pipOpticUri": _star_pip_uri(v["opticInk"], v["optic"]),
        "pipSilverUri": _star_pip_uri(silver, silver_soft),
        "pipSealUri": _star_pip_uri(v["seal"], v["seal"]),
        "quadrantReticleUri": _quadrant_reticle_uri(etch_main, silver, gold_pin, v["optic"]),
        "quadrantStarUri": _quadrant_star_uri(gold_pin, silver, v["optic"]),
        "syntax": syn,
    }


def audit_mode(spec: dict) -> list[str]:
    name = spec["label"]
    surfaces = {
        "paper": spec["paper"],
        "plaque": spec["plaqueFlat"],
        "well": spec["well"],
        "row": spec["rowFlat"],
        "prior": spec["priorFlat"],
        "callout": spec["calloutFlat"],
        "subPlate": spec["subPlateFlat"],
        "backupRef": spec["backupRefFlat"],
        "badBg": spec["badBg"],
        "okBg": spec["okBg"],
    }
    checks = [
        # 正文与次级文字（>= 4.5）
        ("ink/paper", spec["ink"], surfaces["paper"], 4.5),
        ("ink/plaque", spec["ink"], surfaces["plaque"], 4.5),
        ("ink/well", spec["ink"], surfaces["well"], 4.5),
        ("ink/row", spec["ink"], surfaces["row"], 4.5),
        ("ink/prior", spec["ink"], surfaces["prior"], 4.5),
        ("ink/callout", spec["ink"], surfaces["callout"], 4.5),
        ("ink/subPlate", spec["ink"], surfaces["subPlate"], 4.5),
        ("ink/badBg", spec["ink"], surfaces["badBg"], 4.5),
        ("ink/okBg", spec["ink"], surfaces["okBg"], 4.5),
        ("inkSoft/paper", spec["inkSoft"], surfaces["paper"], 4.5),
        ("inkSoft/plaque", spec["inkSoft"], surfaces["plaque"], 4.5),
        ("inkSoft/well", spec["inkSoft"], surfaces["well"], 4.5),
        ("inkSoft/prior", spec["inkSoft"], surfaces["prior"], 4.5),
        ("inkSoft/callout", spec["inkSoft"], surfaces["callout"], 4.5),
        ("inkSoft/subPlate", spec["inkSoft"], surfaces["subPlate"], 4.5),
        ("inkFaint/paper", spec["inkFaint"], surfaces["paper"], 4.5),
        ("inkFaint/plaque", spec["inkFaint"], surfaces["plaque"], 4.5),
        ("inkFaint/well", spec["inkFaint"], surfaces["well"], 4.5),
        ("line/paper", spec["line"], surfaces["paper"], 4.5),
        ("line/plaque", spec["line"], surfaces["plaque"], 4.5),
        ("line/row", spec["line"], surfaces["row"], 4.5),
        ("opticInk/paper", spec["opticInk"], surfaces["paper"], 4.5),
        ("opticInk/plaque", spec["opticInk"], surfaces["plaque"], 4.5),
        ("opticInk/well", spec["opticInk"], surfaces["well"], 4.5),
        ("opticInk/backupRef", spec["opticInk"], surfaces["backupRef"], 4.5),
        ("seal/paper", spec["seal"], surfaces["paper"], 4.5),
        ("seal/prior", spec["seal"], surfaces["prior"], 4.5),
        ("seal/badBg", spec["seal"], surfaces["badBg"], 4.5),
        # 图形点缀、刻线与博物志线稿（>= 3.0）
        ("goldPin/paper", spec["goldPin"], surfaces["paper"], 3.0),
        ("goldPin/plaque", spec["goldPin"], surfaces["plaque"], 3.0),
        ("goldPin/well", spec["goldPin"], surfaces["well"], 3.0),
        ("goldPin/row", spec["goldPin"], surfaces["row"], 3.0),
        ("etchMain/paper", spec["etchMain"], surfaces["paper"], 3.0),
        ("etchMain/plaque", spec["etchMain"], surfaces["plaque"], 3.0),
        ("etchMain/well", spec["etchMain"], surfaces["well"], 3.0),
        ("dream/paper", spec["dream"], surfaces["paper"], 3.0),
        ("dream/plaque", spec["dream"], surfaces["plaque"], 3.0),
        ("folioGold/paper", spec["folioGold"], surfaces["paper"], 3.0),
        ("folioInk/paper", spec["folioInk"], surfaces["paper"], 3.0),
        ("folioGuide/paper", spec["folioGuide"], surfaces["paper"], 3.0),
        ("folioOptic/paper", spec["folioOptic"], surfaces["paper"], 3.0),
    ]
    for wing_s in (spec["wingBg"], spec["wingBgMid"], spec["wingBgEnd"]):
        checks.extend([
            ("wingNum/wing", spec["wingNum"], wing_s, 4.5),
            ("wingFolioGold/wing", spec["wingFolioGold"], wing_s, 3.0),
            ("wingFolioInk/wing", spec["wingFolioInk"], wing_s, 4.5),
            ("wingFolioGuide/wing", spec["wingFolioGuide"], wing_s, 3.0),
            ("wingFolioOptic/wing", spec["wingFolioOptic"], wing_s, 3.0),
        ])

    for role in ("line", "opticInk", "mint", "seal"):
        for s_name in ("paper", "plaque", "row"):
            checks.append((f"{role}/{s_name}", spec[role], surfaces[s_name], 3.0))
    checks.append(("mint/okBg", spec["mint"], surfaces["okBg"], 4.5))

    for role, color in spec["syntax"].items():
        checks.append((f"syntax.{role}/well", color, surfaces["well"], 3.0))

    failures = []
    lowest = None
    for label, fg, bg, threshold in checks:
        ratio = contrast(fg, bg)
        if lowest is None or (ratio - threshold) < (lowest[1] - lowest[2]):
            lowest = (label, ratio, threshold)
        if ratio < threshold:
            failures.append(f"{name}: {label} = {ratio:.2f} < {threshold}")
    print(f"[{name}] {len(checks)} 组对比度检查，最紧的一组 {lowest[0]} = {lowest[1]:.2f}（阈值 {lowest[2]}）")
    return failures


def _css_vars(spec: dict) -> str:
    syn = spec["syntax"]
    pairs = [
        ("--meryu-viewport", spec["viewport"]),
        ("--meryu-paper", spec["paper"]),
        ("--meryu-canvas-bg", spec["canvasBg"]),
        ("--meryu-cover-bg", spec["coverBg"]),
        ("--meryu-section-bg", spec["sectionBg"]),
        ("--meryu-focus-bg", spec["focusBg"]),
        ("--meryu-colophon-bg", spec["colophonBg"]),
        ("--meryu-vesper-thread", spec["vesper"]["thread"]),
        ("--meryu-vesper-gold", spec["vesper"]["gold"]),
        ("--meryu-vesper-gold-hi", spec["vesper"]["goldHi"]),
        ("--meryu-vesper-air-a", spec["vesper"]["airA"]),
        ("--meryu-vesper-air-b", spec["vesper"]["airB"]),
        ("--meryu-vesper-orb-a", spec["vesper"]["orbA"]),
        ("--meryu-vesper-orb-b", spec["vesper"]["orbB"]),
        ("--meryu-vesper-mist", spec["vesper"]["mist"]),
        ("--meryu-vesper-peak", spec["vesper"]["peak"]),
        ("--meryu-vesper-opacity", spec["vesper"]["opacity"]),
        ("--meryu-vesper-orb-op", spec["vesper"]["orbOp"]),
        ("--meryu-vesper-peak-op", spec["vesper"]["peakOp"]),
        ("--meryu-vesper-air-op", spec["vesper"]["airOp"]),
        ("--meryu-vesper-day-cloud-op", spec["vesper"]["dayCloudOp"]),
        ("--meryu-sky-tint", spec["skyTint"]),
        ("--meryu-dream-mist", spec["dreamMist"]),
        ("--meryu-specular", spec["specular"]),
        ("--meryu-aurora-op-a", spec["auroraOpA"]),
        ("--meryu-aurora-op-b", spec["auroraOpB"]),
        ("--meryu-wing-wash-a", spec["wingWashA"]),
        ("--meryu-wing-wash-b", spec["wingWashB"]),
        ("--meryu-astro-ribbon-a", spec["astroRibbonA"]),
        ("--meryu-astro-ribbon-b", spec["astroRibbonB"]),
        ("--meryu-wing-mist", spec["wingMist"]),
        ("--meryu-wing-num-shadow", spec["wingNumShadow"]),
        ("--meryu-wing-seam-hi", spec["wingSeamHi"]),
        ("--meryu-stage-shadow", spec["stageShadow"]),
        ("--meryu-card", spec["card"]),
        ("--meryu-plaque-bg", spec["plaqueBg"]),
        ("--meryu-plaque-outer", spec["plaqueOuter"]),
        ("--meryu-plaque-inner", spec["plaqueInner"]),
        ("--meryu-plaque-shadow", spec["plaqueShadow"]),
        ("--meryu-well", spec["well"]),
        ("--meryu-rule", spec["rule"]),
        ("--meryu-ink", spec["ink"]),
        ("--meryu-ink-soft", spec["inkSoft"]),
        ("--meryu-ink-faint", spec["inkFaint"]),
        ("--meryu-etch", spec["etchMain"]),
        ("--meryu-silver", spec["silver"]),
        ("--meryu-silver-soft", spec["silverSoft"]),
        ("--meryu-gold-pin", spec["goldPin"]),
        ("--meryu-gold-hi", spec["goldHi"]),
        ("--meryu-dream", spec["dream"]),
        ("--meryu-rim-hi", spec["rimHi"]),
        ("--meryu-shadow-soft", spec["shadowSoft"]),
        ("--meryu-plate-glaze", spec["plateGlaze"]),
        ("--meryu-plate-rim", spec["plateRim"]),
        ("--meryu-toc-slip-bg", spec["tocSlipBg"]),
        ("--meryu-toc-slip-shadow", spec["tocSlipShadow"]),
        ("--meryu-dim", spec["dim"]),
        ("--meryu-line", spec["line"]),
        ("--meryu-optic", spec["optic"]),
        ("--meryu-optic-ink", spec["opticInk"]),
        ("--meryu-beam", spec["beam"]),
        ("--meryu-mint", spec["mint"]),
        ("--meryu-seal", spec["seal"]),
        ("--meryu-ok-bg", spec["okBg"]),
        ("--meryu-bad-bg", spec["badBg"]),
        ("--meryu-prism-a", spec["prismA"]),
        ("--meryu-prism-b", spec["prismB"]),
        ("--meryu-seam", spec["seam"]),
        ("--meryu-selection", spec["selection"]),
        ("--meryu-row-band", spec["rowBand"]),
        ("--meryu-astrolabe-color", spec["astrolabeColor"]),
        ("--meryu-astrolabe-opacity", spec["astrolabeOpacity"]),
        ("--meryu-wing-bg", spec["wingBg"]),
        ("--meryu-wing-bg-mid", spec["wingBgMid"]),
        ("--meryu-wing-bg-end", spec["wingBgEnd"]),
        ("--meryu-wing-glow", spec["wingGlow"]),
        ("--meryu-wing-ring", spec["wingRing"]),
        ("--meryu-wing-num", spec["wingNum"]),
        ("--meryu-wing-seam-a", spec["wingSeamA"]),
        ("--meryu-wing-seam-b", spec["wingSeamB"]),
        ("--meryu-lining-a", spec["liningA"]),
        ("--meryu-lining-b", spec["liningB"]),
        ("--meryu-lining-edge", spec["liningEdge"]),
        ("--meryu-wing-folio-gold", spec["wingFolioGold"]),
        ("--meryu-wing-folio-ink", spec["wingFolioInk"]),
        ("--meryu-wing-folio-guide", spec["wingFolioGuide"]),
        ("--meryu-wing-folio-optic", spec["wingFolioOptic"]),
        ("--meryu-folio-gold", spec["folioGold"]),
        ("--meryu-folio-ink", spec["folioInk"]),
        ("--meryu-folio-guide", spec["folioGuide"]),
        ("--meryu-folio-optic", spec["folioOptic"]),
        ("--meryu-heading-rule", spec["headingRuleUri"]),
        ("--meryu-cover-lead-svg", spec["coverLeadUri"]),
        ("--meryu-footer-tip-svg", spec["footerTipUri"]),
        ("--meryu-footer-tip-app-svg", spec["footerTipAppUri"]),
        ("--meryu-toc-active-svg", spec["tocActiveUri"]),
        ("--meryu-hr-svg", spec["hrUri"]),
        ("--meryu-bullet-svg", spec["bulletUri"]),
        ("--meryu-bullet-seal-svg", spec["bulletSealUri"]),
        ("--meryu-sub-bullet-svg", spec["subBulletUri"]),
        ("--meryu-duet-gold-svg", spec["duetGoldUri"]),
        ("--meryu-duet-seal-svg", spec["duetSealUri"]),
        ("--meryu-plaque-arc-gold-svg", spec["plaqueArcGoldUri"]),
        ("--meryu-plaque-arc-seal-svg", spec["plaqueArcSealUri"]),
        ("--meryu-orbit-halo-svg", spec["orbitHaloUri"]),
        ("--meryu-takeaway-lead-svg", spec["takeawayLeadUri"]),
        ("--meryu-takeaway-horizon-svg", spec["takeawayHorizonUri"]),
        ("--meryu-dial-arc-svg", spec["dialArcUri"]),
        ("--meryu-wakelet-svg", spec["wakeletUri"]),
        ("--meryu-pluck-svg", spec["pluckUri"]),
        ("--meryu-skim-svg", spec["skimUri"]),
        ("--meryu-lilt-tail-svg", spec["liltTailUri"]),
        ("--meryu-math-brace-l-svg", spec["mathBraceLeftUri"]),
        ("--meryu-math-brace-r-svg", spec["mathBraceRightUri"]),
        ("--meryu-vernier-tip-gold-svg", spec["vernierTipGoldUri"]),
        ("--meryu-vernier-tip-silver-svg", spec["vernierTipSilverUri"]),
        ("--meryu-vernier-tip-seal-svg", spec["vernierTipSealUri"]),
        ("--meryu-quote-svg", spec["quoteUri"]),
        ("--meryu-quote-horizon-svg", spec["quoteHorizonUri"]),
        ("--meryu-diptych-axis-svg", spec["diptychAxisUri"]),
        ("--meryu-diptych-prior-rule-svg", spec["diptychPriorRuleUri"]),
        ("--meryu-diptych-ours-rule-svg", spec["diptychOursRuleUri"]),
        ("--meryu-theorem-head-svg", spec["theoremHeadUri"]),
        ("--meryu-theorem-foot-svg", spec["theoremFootUri"]),
        ("--meryu-focus-rail-svg", spec["focusRailUri"]),
        ("--meryu-focus-backdrop-svg", spec["focusBackdropUri"]),
        ("--meryu-pip-gold-svg", spec["pipGoldUri"]),
        ("--meryu-pip-optic-svg", spec["pipOpticUri"]),
        ("--meryu-pip-silver-svg", spec["pipSilverUri"]),
        ("--meryu-pip-seal-svg", spec["pipSealUri"]),
        ("--meryu-quadrant-reticle-svg", spec["quadrantReticleUri"]),
        ("--meryu-quadrant-star-svg", spec["quadrantStarUri"]),
    ]
    for k, val in syn.items():
        pairs.append((f"--meryu-syn-{k}", val))
    return "\n".join(f"    {k}: {v};" for k, v in pairs)


def build_css(dark: dict, light: dict, variants: dict) -> str:
    base = set(_css_vars(light).splitlines())
    styles = []
    for key, spec in variants.items():
        styles.append(f':root[data-mode="light"][data-paper="{key}"] {{')
        styles.extend(rule for rule in _css_vars(spec).splitlines() if rule not in base)
        styles.append('}')
    papers = "\n".join(styles)
    tan_235 = math.tan(math.radians(23.5))
    dx_pct = (900.0 * tan_235 / 1600.0) * 100.0
    top_pct = 45.0
    bot_pct = round(top_pct - dx_pct, 2)

    return f"""/* 由 slides/build.py 自动生成，请勿手改。 */
@import url("./vendor/fonts/index.css");
@import url("./vendor/fonts/wght-italic.css");

:root,
:root[data-mode="dark"] {{
    color-scheme: dark;
    --meryu-font-serif: 'Cormorant Garamond Variable', 'Cormorant Garamond', 'Noto Serif CJK SC', 'Noto Serif SC', 'Source Han Serif SC', Georgia, serif;
    --meryu-font-sans: 'Source Han Sans CN', '思源黑体 CN', 'Noto Sans CJK SC', system-ui, -apple-system, sans-serif;
    --meryu-font-mono: 'Maple Mono NF CN', 'Maple Mono', ui-monospace, 'SFMono-Regular', monospace;
    --meryu-ease-out: cubic-bezier(0.16, 1, 0.3, 1);

    --meryu-text-heading: 41px;
    --meryu-text-body: 22px;
    --meryu-text-sm: 18.5px;

    --meryu-pad-x: 80px;
    --meryu-pad-top: 58px;
    --meryu-pad-bottom: 64px;
    --meryu-slash-top: {top_pct}%;
    --meryu-slash-bot: {bot_pct}%;
{_css_vars(dark)}
}}

:root[data-mode="light"] {{
    color-scheme: light;
{_css_vars(light)}
}}

{papers}
:root[data-mode="light"][data-paper="prism"] {{ --dial-mix: 83%; }}
:root:not([data-mode="light"]) [data-action="paper"] {{display:none;}}
/* ---------- 宿主与视口舞台 ---------- */
.reveal-viewport {{
    background: var(--meryu-viewport);
    color: var(--meryu-ink);
    transition: background-color 220ms var(--meryu-ease-out), color 220ms var(--meryu-ease-out);
}}

.reveal {{
    --r-background-color: var(--meryu-paper);
    --r-main-font: var(--meryu-font-serif);
    --r-main-font-size: var(--meryu-text-body);
    --r-main-color: var(--meryu-ink);
    --r-heading-font: var(--meryu-font-serif);
    --r-heading-color: var(--meryu-ink);
    --r-heading-text-transform: none;
    --r-heading-text-shadow: none;
    --r-heading-font-weight: 600;
    --r-code-font: var(--meryu-font-mono);
    --r-link-color: var(--meryu-optic-ink);
    --r-selection-background-color: var(--meryu-selection);
    --r-selection-color: var(--meryu-ink);
    font-family: var(--meryu-font-sans);
    font-size: var(--meryu-text-body);
    color: var(--meryu-ink);
    font-feature-settings: "kern" 1, "liga" 1;
}}

.reveal ::selection {{
    background: var(--meryu-selection);
    color: var(--meryu-ink);
}}

.reveal :focus-visible {{
    outline: 2px solid var(--meryu-optic);
    outline-offset: 3px;
}}

/* ---------- 1. 画布布局（互斥选择器，杜绝 flex 与 grid 覆盖冲突） ---------- */
.reveal .slides {{
    text-align: left;
}}

.reveal .slides section[hidden] {{
    display: none !important;
}}

.reveal .slides > section:not([hidden]):not(.stack):not([data-variant="section"]),
.reveal .slides > section > section:not([hidden]):not([data-variant="section"]),
html.print-pdf .reveal .slides .pdf-page > section:not([data-variant="section"]) {{
    display: flex !important;
    flex-direction: column;
    justify-content: flex-start;
    align-items: stretch;
    width: 100%;
    height: 100%;
    top: 0 !important;
    padding: var(--meryu-pad-top) var(--meryu-pad-x) var(--meryu-pad-bottom);
    box-sizing: border-box;
    background: var(--meryu-canvas-bg);
    box-shadow: var(--meryu-stage-shadow);
    border-radius: 3px;
    overflow: hidden;
}}

.reveal .slides > section[data-variant="section"]:not([hidden]),
.reveal .slides > section > section[data-variant="section"]:not([hidden]),
html.print-pdf .reveal .slides .pdf-page > section[data-variant="section"] {{
    display: grid !important;
    grid-template-columns: 43% 57%;
    align-items: center;
    width: 100%;
    height: 100%;
    top: 0 !important;
    padding: 0;
    box-sizing: border-box;
    background: var(--meryu-section-bg);
    box-shadow: var(--meryu-stage-shadow);
    border-radius: 3px;
    overflow: hidden;
}}

/* ---------- M01 书页铜版套印框（单一 SVG 矢量坐标系、8px 净距平行套印角、左右不封口） ---------- */
.meryu-sheet-frame {{
    position: absolute;
    inset: 20px 26px;
    pointer-events: none;
    z-index: 3;
}}

.meryu-sheet-frame svg {{
    display: block;
    width: 100%;
    height: 100%;
}}

.meryu-sheet-frame .meryu-sheet-tl[hidden] {{
    display: none;
}}

/* ---------- M02 双声部挑锋中西混排页脚（80px 版心对齐、《星回》尾笔游标送页码） ---------- */
.meryu-footer {{
    position: absolute;
    left: 80px;
    right: 136px;
    bottom: 14px;
    height: 22px;
    display: flex;
    align-items: center;
    gap: 14px;
    font-family: var(--meryu-font-serif);
    font-size: 13.8px;
    letter-spacing: 0.05em;
    color: var(--meryu-ink-faint);
    font-variant-numeric: tabular-nums;
    pointer-events: none;
    z-index: 4;
}}

.meryu-footer-left {{
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 0;
    background: transparent;
    white-space: nowrap;
    flex-shrink: 0;
}}

.meryu-footer-deck {{
    font-family: var(--meryu-font-serif);
    font-size: 13.5px;
    letter-spacing: 0.06em;
    color: var(--meryu-ink-faint);
}}

.meryu-footer-sep {{
    display: inline-block;
    width: 1.2px;
    height: 12px;
    background: linear-gradient(180deg, var(--meryu-gold-pin), var(--meryu-silver-soft));
    opacity: 0.72;
    transform: rotate(23.5deg);
    flex-shrink: 0;
}}

.meryu-footer-chapter {{
    font-family: var(--meryu-font-serif);
    font-size: 13.8px;
    font-weight: 500;
    letter-spacing: 0.05em;
    color: var(--meryu-ink-soft);
}}

/* 《星回》尾笔式同轴双声部导丝：主轨精确衔接右端空心针尖菱形左尖（164 - 19 = 145px），零重叠零斜杠错位 */
.meryu-footer-rail {{
    flex: 1 1 auto;
    min-width: 48px;
    height: 14px;
    background:
        var(--meryu-footer-tip-svg) no-repeat right center / 164px 14px,
        linear-gradient(
            90deg,
            transparent 0%,
            color-mix(in srgb, var(--meryu-silver-soft) 24%, transparent) 28%,
            color-mix(in srgb, var(--meryu-silver) 52%, transparent) calc(100% - 140px),
            color-mix(in srgb, var(--meryu-gold-pin) 86%, transparent) 100%
        ) no-repeat left 5.4px / calc(100% - 19px) 1.15px;
}}

.meryu-footer:has(.meryu-footer-right.is-appendix) .meryu-footer-rail {{
    background:
        var(--meryu-footer-tip-app-svg) no-repeat right center / 164px 14px,
        linear-gradient(
            90deg,
            transparent 0%,
            color-mix(in srgb, var(--meryu-silver-soft) 24%, transparent) 28%,
            color-mix(in srgb, var(--meryu-silver) 52%, transparent) calc(100% - 140px),
            color-mix(in srgb, var(--meryu-optic-ink) 88%, transparent) 100%
        ) no-repeat left 5.4px / calc(100% - 19px) 1.15px;
}}

.meryu-footer-right {{
    display: inline-flex;
    align-items: baseline;
    gap: 6px;
    padding: 0;
    background: transparent;
    white-space: nowrap;
    flex-shrink: 0;
}}

.meryu-page-prefix {{
    font-family: var(--meryu-font-serif);
    font-size: 12.5px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: var(--meryu-ink-faint);
}}

.meryu-page-num {{
    font-family: 'Cormorant Garamond Variable', 'Cormorant Garamond', var(--meryu-font-serif);
    font-style: italic;
    font-weight: 600;
    font-size: 17px;
    line-height: 1;
    color: var(--meryu-line);
    letter-spacing: 0.04em;
}}

.meryu-page-total {{
    font-family: 'Cormorant Garamond Variable', 'Cormorant Garamond', var(--meryu-font-serif);
    font-style: italic;
    font-weight: 400;
    font-size: 13.5px;
    line-height: 1;
    color: var(--meryu-ink-faint);
    letter-spacing: 0.04em;
}}

.meryu-footer-right.is-appendix .meryu-page-prefix,
.meryu-footer-right.is-appendix .meryu-page-num {{
    color: var(--meryu-optic-ink);
}}

/* ---------- 2. 排印与章回游标眉线 ---------- */
.reveal h1,
.reveal h2,
.reveal h3 {{
    font-family: var(--meryu-font-serif);
    color: var(--meryu-ink);
    font-weight: 600;
    text-transform: none;
    margin: 0;
}}

.reveal h1 {{
    font-size: 66px;
    line-height: 1.14;
    letter-spacing: 0.03em;
}}

/* 正文页标题：固定基线 + 同轴空心针尖菱形双声部铜版尺 */
.reveal .slides section:not([data-variant="cover"]):not([data-variant="section"]):not([data-variant="folio"]):not([data-variant="toc"]):not([data-variant="focus"]):not([data-variant="colophon"]) > h2:first-of-type,
.reveal .slides section[data-markdown] > h2:first-of-type,
.reveal .slides section[data-markdown] > div > h2:first-of-type {{
    position: relative;
    font-size: var(--meryu-text-heading);
    line-height: 1.26;
    letter-spacing: 0.03em;
    padding-bottom: 18px;
    margin-bottom: 22px;
    background-image: var(--meryu-heading-rule);
    background-repeat: no-repeat;
    background-position: left bottom;
    background-size: 100% 16px;
    flex-shrink: 0;
}}

.reveal h3 {{
    font-size: 23px;
    line-height: 1.38;
    font-weight: 600;
    letter-spacing: 0.03em;
    color: var(--meryu-ink);
    margin-bottom: 10px;
}}

.reveal p,
.reveal ul li,
.reveal ol li {{
    font-size: var(--meryu-text-body);
    line-height: 1.66;
    color: var(--meryu-ink-soft);
}}

.reveal p {{
    margin: 0 0 14px;
    max-width: 62ch;
}}

.reveal p:last-child {{
    margin-bottom: 0;
}}

.reveal strong,
.reveal b {{
    color: var(--meryu-ink);
    font-weight: 650;
}}

.reveal em,
.reveal i {{
    font-family: var(--meryu-font-serif);
    font-style: italic;
    color: var(--meryu-ink);
}}

.reveal mark {{
    background: var(--meryu-selection);
    color: var(--meryu-ink);
    padding: 0.04em 0.32em;
    border-bottom: 1px solid var(--meryu-optic);
    border-radius: 2px;
}}

.reveal a {{
    color: var(--meryu-optic-ink);
    text-decoration: underline;
    text-decoration-color: color-mix(in srgb, var(--meryu-optic-ink) 42%, transparent);
    text-underline-offset: 0.24em;
}}

.reveal a:hover {{
    color: var(--meryu-gold-pin);
    text-decoration-color: var(--meryu-gold-pin);
}}

.reveal hr {{
    border: 0;
    height: 22px;
    margin: 16px 0;
    background-image: var(--meryu-hr-svg);
    background-repeat: no-repeat;
    background-position: center;
    background-size: min(100%, 600px) 22px;
    flex-shrink: 0;
}}

/* 列表：一级空心针尖菱标 + 二级青银微菱 + 斜体罗马刻度序号 */
.reveal ul,
.reveal ol {{
    margin: 0 0 14px;
    padding-left: 0;
    list-style: none;
}}

.reveal ul li,
.reveal ol li {{
    position: relative;
    padding-left: 30px;
    margin-bottom: 10px;
}}

.reveal ul li:last-child,
.reveal ol li:last-child {{
    margin-bottom: 0;
}}

.reveal ul > li::before {{
    content: "";
    position: absolute;
    left: 2px;
    top: 0.50em;
    width: 17px;
    height: 12px;
    background: var(--meryu-bullet-svg) no-repeat left center / contain;
}}

.reveal ul ul {{
    margin-top: 7px;
}}

.reveal ul ul > li {{
    padding-left: 24px;
    font-size: 0.94em;
    color: var(--meryu-ink-soft);
}}

.reveal ul ul > li::before {{
    width: 11px;
    height: 9px;
    left: 4px;
    top: 0.56em;
    background: var(--meryu-sub-bullet-svg) no-repeat left center / contain;
    border: 0;
    transform: none;
}}

.reveal ol {{
    counter-reset: meryu-ol;
}}

.reveal ol > li {{
    counter-increment: meryu-ol;
    padding-left: 42px;
}}

.reveal ol > li::before {{
    content: counter(meryu-ol, upper-roman);
    position: absolute;
    left: 0;
    top: 0.06em;
    width: 26px;
    padding-right: 7px;
    text-align: right;
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-weight: 600;
    color: var(--meryu-gold-pin);
    border-right: 1px solid color-mix(in srgb, var(--meryu-gold-pin) 34%, transparent);
    line-height: 1.35;
}}

/* ---------- 3. 七件精雕核心构件 ---------- */

/* 构件一：大曲率天球掠角重点卷叶（.plaque —— 局部窥见宏大星轨，完整分度弧+切线 vs 警示态断裂错位弧） */
.plaque {{
    position: relative;
    padding: 14px 24px 18px 66px;
    background:
        var(--meryu-plaque-arc-gold-svg) left top / 192px 162px no-repeat;
    border: 0;
    box-shadow: none;
    box-sizing: border-box;
}}

.plaque::before,
.plaque::after {{
    display: none;
}}

.plaque h3 {{
    color: var(--meryu-line);
    padding-bottom: 16px;
    margin-bottom: 8px;
    border-bottom: 0;
}}

.plaque-seal {{
    background:
        var(--meryu-plaque-arc-seal-svg) left top / 192px 162px no-repeat;
}}

.plaque-seal h3 {{
    color: var(--meryu-seal);
}}

.plaque-seal ul > li::before {{
    background-image: var(--meryu-bullet-seal-svg);
}}

/* 构件二：棱镜折射观星引文（blockquote —— -23.5° 错位双线折射光柱 + 底部地平切轨星结）与天球地平底托批注（.takeaway） */
.reveal blockquote {{
    position: relative;
    width: 100%;
    margin: 14px 0;
    padding: 14px 20px 14px 54px;
    background: none;
    border: 0;
    border-radius: 0;
    box-shadow: none;
    font-family: var(--meryu-font-serif);
    font-style: normal;
    font-size: 22.5px;
    line-height: 1.66;
    color: var(--meryu-ink);
    box-sizing: border-box;
}}

.reveal blockquote::before {{
    content: "";
    position: absolute;
    left: 4px;
    top: 6px;
    width: 40px;
    height: 96px;
    background: var(--meryu-quote-svg) no-repeat center / contain;
    pointer-events: none;
}}

/* 底部水平地平弧与偏心椭圆轨道切结 */
.reveal blockquote::after {{
    content: "";
    position: absolute;
    left: 44px;
    right: 0;
    bottom: 42px;
    height: 30px;
    background: var(--meryu-quote-horizon-svg) right center / 100% 30px no-repeat;
    pointer-events: none;
}}

.reveal blockquote p {{
    font-family: var(--meryu-font-serif);
    font-size: 22.5px;
    color: var(--meryu-ink);
    margin-bottom: 36px;
}}

.reveal blockquote cite {{
    display: block;
    text-align: right;
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: var(--meryu-text-sm);
    color: var(--meryu-ink-soft);
    padding-top: 4px;
}}

.reveal blockquote cite::before {{
    content: "— ";
    font-style: normal;
    color: var(--meryu-gold-pin);
}}

.takeaway {{
    position: relative;
    margin-top: auto;
    width: 100%;
    padding: 8px 16px 28px 36px;
    text-align: left;
    font-family: var(--meryu-font-serif);
    font-size: 20.5px;
    line-height: 1.54;
    color: var(--meryu-ink);
    background: none;
    border: 0;
    border-radius: 0;
    box-shadow: none;
    box-sizing: border-box;
}}

.takeaway strong {{
    color: var(--meryu-line);
    font-weight: 600;
}}

.takeaway::before {{
    content: "";
    position: absolute;
    left: 10px;
    top: 17px;
    width: 12px;
    height: 12px;
    background: var(--meryu-pip-gold-svg) no-repeat center / contain;
    pointer-events: none;
}}

.takeaway::after {{
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    bottom: 2px;
    height: 20px;
    background: var(--meryu-skim-svg) left center / min(540px, 92%) 18px no-repeat;
    pointer-events: none;
}}

/* 构件三：星轨演进轴（.orbit-steps）—— 双声部天球航迹 + 完整保留罗马序号 + 醒灯斜环节点 */
.orbit-steps {{
    position: relative;
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 18px;
    padding: 8px 0 6px;
    margin-bottom: 20px;
}}

.orbit-steps::before {{
    content: "";
    position: absolute;
    left: 26px;
    right: 26px;
    top: 37px;
    height: 1.2px;
    background: linear-gradient(90deg, transparent, var(--meryu-silver) 8%, var(--meryu-gold-pin) 46%, var(--meryu-silver) 92%, transparent);
    opacity: 0.58;
    z-index: 0;
}}

.orbit-steps::after {{
    content: "";
    position: absolute;
    left: 48px;
    right: 48px;
    top: 41.5px;
    height: 0.8px;
    background: linear-gradient(90deg, transparent, var(--meryu-silver-soft) 14%, var(--meryu-silver-soft) 86%, transparent);
    opacity: 0.36;
    z-index: 0;
}}

.orbit-step {{
    position: relative;
    z-index: 1;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    padding: 10px 14px 12px;
    border-radius: 2px;
    border: 1px solid transparent;
    box-sizing: border-box;
}}

.orbit-step.fragment {{ padding-bottom: 20px; }}
.orbit-step:is(.is-active, .current-fragment) {{
    padding-bottom: 20px;
    background:
        var(--meryu-pluck-svg) 12px bottom / 146px 12px no-repeat;
    border-color: transparent;
    box-shadow: none;
}}

.orbit-node {{
    position: relative;
    width: 38px;
    height: 38px;
    border-radius: 50%;
    background: var(--meryu-paper);
    border: 1px solid color-mix(in srgb, var(--meryu-silver) 52%, transparent);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: var(--meryu-font-serif);
    font-weight: 600;
    font-size: 15.5px;
    color: var(--meryu-ink-soft);
    margin-bottom: 11px;
    box-shadow: none;
}}

.orbit-step:is(.is-active, .current-fragment) .orbit-node {{
    border-color: var(--meryu-gold-pin);
    color: var(--meryu-gold-pin);
    font-weight: 700;
    background: var(--meryu-card);
    box-shadow: none;
}}

.orbit-step:is(.is-active, .current-fragment) .orbit-node::after {{
    content: "";
    position: absolute;
    inset: -7px;
    background: var(--meryu-orbit-halo-svg) no-repeat center / contain;
    pointer-events: none;
}}

.orbit-step strong {{
    font-family: var(--meryu-font-serif);
    font-size: 21px;
    margin-bottom: 3px;
}}

.orbit-step:is(.is-active, .current-fragment) strong {{
    color: var(--meryu-line);
}}

.orbit-step span {{
    font-size: var(--meryu-text-sm);
    line-height: 1.48;
    color: var(--meryu-ink-faint);
}}

/* 构件四：天文历书大读数（.dial-stat —— 顶眉一缕轻羽弦弧 + 水痕短笔，拒绝仪表盘与卡片框） */
.dial-stat {{
    position: relative;
    padding: 36px 14px 12px;
    text-align: center;
    background: var(--meryu-dial-arc-svg) no-repeat center top / 206px 30px;
    border: 0;
    box-shadow: none;
}}

.dial-stat::after {{
    display: none;
}}

.dial-value {{
    font-family: var(--meryu-font-serif);
    font-size: 54px;
    font-weight: 600;
    line-height: 1.05;
    color: var(--meryu-ink);
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.01em;
    padding-bottom: 10px;
    background: var(--meryu-wakelet-svg) no-repeat center bottom / 116px 8px;
}}

.dial-unit {{
    font-size: 20px;
    font-weight: 500;
    color: var(--meryu-line);
    margin-left: 5px;
}}

.dial-label {{
    margin-top: 8px;
    font-size: var(--meryu-text-sm);
    color: var(--meryu-ink-soft);
}}

.dial-delta {{
    display: inline-block;
    margin-top: 5px;
    padding: 0;
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: 15.5px;
    color: var(--meryu-optic-ink);
    background: none;
    border: 0;
}}

.dial-delta::before {{
    display: none;
}}

/* 构件五：古典星历双线表（table）与完整闭合铜版微铭签（.tag） */
.reveal table {{
    width: 100%;
    margin: 6px 0 14px;
    border-collapse: collapse;
    border-top: 1.4px solid color-mix(in srgb, var(--meryu-gold-pin) 76%, var(--meryu-silver));
    border-bottom: 1.4px solid color-mix(in srgb, var(--meryu-silver) 64%, transparent);
    font-size: var(--meryu-text-sm);
    font-variant-numeric: tabular-nums;
}}

.reveal table thead th {{
    padding: 13px 14px 11px;
    font-family: var(--meryu-font-serif);
    font-weight: 600;
    font-size: 18px;
    letter-spacing: 0.04em;
    color: var(--meryu-line);
    background: linear-gradient(90deg, color-mix(in srgb, var(--meryu-silver) 38%, transparent), transparent 92%) left 3px / 100% 0.8px no-repeat;
    border-top: 0;
    border-bottom: 1px solid color-mix(in srgb, var(--meryu-gold-pin) 48%, var(--meryu-plaque-outer));
    text-align: left;
}}

.reveal table tbody td,
.reveal table tbody th {{
    padding: 12px 14px;
    color: var(--meryu-ink-soft);
    border-bottom: 1px solid color-mix(in srgb, var(--meryu-silver-soft) 14%, transparent);
    vertical-align: middle;
}}

.reveal table tbody tr:last-child :is(td, th) {{
    border-bottom: 0;
}}

.reveal table tr.is-current {{
    background:
        linear-gradient(90deg, var(--meryu-gold-pin) 0%, color-mix(in srgb, var(--meryu-optic-ink) 45%, transparent) 44%, transparent 94%) left top / 100% 1px no-repeat,
        linear-gradient(90deg, color-mix(in srgb, var(--meryu-gold-pin) 72%, transparent) 0%, color-mix(in srgb, var(--meryu-silver) 32%, transparent) 48%, transparent 94%) left bottom / 100% 1px no-repeat,
        linear-gradient(90deg, color-mix(in srgb, var(--meryu-card) 68%, transparent) 0%, transparent 92%);
}}

.reveal table tr.is-current td:first-child {{
    position: relative;
    padding-left: 28px;
    color: var(--meryu-ink);
    font-weight: 600;
    box-shadow: none;
}}

.reveal table tr.is-current td:first-child::before {{
    content: "";
    position: absolute;
    left: 8px;
    top: 50%;
    width: 12px;
    height: 12px;
    transform: translateY(-50%);
    background: var(--meryu-pip-gold-svg) no-repeat center / contain;
}}

.reveal table th[align="right"],
.reveal table td[align="right"] {{
    text-align: right;
    font-variant-numeric: tabular-nums;
}}

/* 书卷旁注状态字标（.tag —— 彻底废除 clip-path 切角框，改用星点 + 细底丝纯粹排印） */
.tag {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 1px 4px 3px 0;
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: 15.5px;
    font-weight: 600;
    letter-spacing: 0.04em;
    color: var(--meryu-line);
    background: linear-gradient(90deg, color-mix(in srgb, var(--meryu-silver) 52%, transparent), transparent 95%) left bottom / 100% 1px no-repeat;
    border: 0;
    clip-path: none;
    vertical-align: middle;
}}

.tag::before {{
    content: "";
    width: 10px;
    height: 10px;
    background: var(--meryu-pip-silver-svg) no-repeat center / contain;
    border: 0;
    transform: none;
    flex-shrink: 0;
}}

.tag-optic {{
    color: var(--meryu-optic-ink);
    background: linear-gradient(90deg, color-mix(in srgb, var(--meryu-optic-ink) 56%, transparent), transparent 95%) left bottom / 100% 1px no-repeat;
}}

.tag-optic::before {{
    background-image: var(--meryu-pip-optic-svg);
}}

.tag-seal {{
    color: var(--meryu-seal);
    background: linear-gradient(90deg, color-mix(in srgb, var(--meryu-seal) 56%, transparent), transparent 95%) left bottom / 100% 1px no-repeat;
}}

.tag-seal::before {{
    background-image: var(--meryu-pip-seal-svg);
}}

/* 构件六：安静纸槽代码段（pre > code，零 45 度机甲切角）与书法弯月括弧公式（.math-plate） */
.reveal :not(pre) > code {{
    font-family: var(--meryu-font-mono);
    font-size: 0.84em;
    color: var(--meryu-optic-ink);
    background: color-mix(in srgb, var(--meryu-well) 76%, transparent);
    border: 0;
    border-bottom: 1px solid color-mix(in srgb, var(--meryu-optic-ink) 28%, var(--meryu-seam));
    padding: 0.03em 0.32em;
}}

.reveal pre {{
    position: relative;
    width: 100%;
    margin: 10px 0 14px;
    background:
        var(--meryu-lilt-tail-svg) -14px bottom / 28px 100% no-repeat,
        linear-gradient(90deg, var(--meryu-gold-pin) 0%, color-mix(in srgb, var(--meryu-optic-ink) 38%, transparent) 38%, color-mix(in srgb, var(--meryu-silver) 22%, transparent) 82%, transparent 96%) left top / calc(100% - 118px) 1.2px no-repeat,
        linear-gradient(90deg, transparent, color-mix(in srgb, var(--meryu-silver) 30%, transparent) 36%, transparent) right top / 22px 1.2px no-repeat,
        linear-gradient(90deg, color-mix(in srgb, var(--meryu-silver) 32%, transparent), transparent 88%) left bottom / 100% 1px no-repeat,
        linear-gradient(180deg, color-mix(in srgb, var(--meryu-well) 74%, transparent) 0%, color-mix(in srgb, var(--meryu-well) 46%, transparent) 100%);
    border: 0;
    border-radius: 0;
    clip-path: none;
    box-shadow: none;
    font-family: var(--meryu-font-mono);
    font-size: 18px;
    line-height: 1.59;
    box-sizing: border-box;
}}

.reveal pre::before {{
    content: "";
    position: absolute;
    left: 0;
    top: -5px;
    width: 11px;
    height: 11px;
    background: var(--meryu-pip-gold-svg) no-repeat center / contain;
    pointer-events: none;
}}

.reveal pre[data-lang]::after {{
    content: attr(data-lang);
    position: absolute;
    top: -11px;
    right: 26px;
    padding: 0;
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-weight: 600;
    font-size: 14.5px;
    letter-spacing: 0.08em;
    color: var(--meryu-gold-pin);
    background: transparent;
    border: 0;
    pointer-events: none;
}}

.reveal pre code {{
    display: block;
    padding: 18px 22px 16px 32px;
    max-height: 520px;
    background: transparent;
    color: var(--meryu-syn-variable);
    font-family: var(--meryu-font-mono);
    tab-size: 4;
    overflow-x: auto;
}}

/* 古典专著式书法弯月括弧公式（.math-plate —— 无外框、无卡角） */
.math-plate {{
    position: relative;
    width: 100%;
    margin: 12px 0 14px;
    padding: 10px 6px 8px;
    background: radial-gradient(54% 85% at 50% 44%, color-mix(in srgb, var(--meryu-card) 68%, transparent) 0%, transparent 100%);
    border: 0;
    box-shadow: none;
    box-sizing: border-box;
}}

.math-plate-stage {{
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 20px;
    width: fit-content;
    max-width: 100%;
    margin: 0 auto;
    padding: 4px 40px;
    box-sizing: border-box;
}}

.math-plate-stage::before,
.math-plate-stage::after {{
    content: "";
    position: absolute;
    top: 50%;
    width: 24px;
    height: 82px;
    transform: translateY(-50%);
    pointer-events: none;
}}

.math-plate-stage::before {{
    left: 0;
    background: var(--meryu-math-brace-l-svg) no-repeat left center / contain;
}}

.math-plate-stage::after {{
    right: 0;
    background: var(--meryu-math-brace-r-svg) no-repeat right center / contain;
}}

.math-plate-expr {{
    flex: 0 1 auto;
    min-width: 0;
    text-align: center;
    overflow-x: auto;
}}

.math-plate-expr .katex-display {{
    margin: 0.25em 0;
}}

.math-num {{
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-weight: 600;
    font-size: 17px;
    letter-spacing: 0.04em;
    color: var(--meryu-gold-pin);
    white-space: nowrap;
    flex-shrink: 0;
}}

.math-gloss {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: center;
    gap: 10px 22px;
    margin-top: 12px;
    padding-top: 10px;
    border-top: 1px solid transparent;
    border-image: linear-gradient(90deg, transparent, var(--meryu-plaque-outer) 20%, var(--meryu-plaque-outer) 80%, transparent) 1;
    font-size: 14.5px;
    color: var(--meryu-ink-soft);
}}

.math-gloss-item {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
}}

.math-gloss-dot {{
    width: 10px;
    height: 3px;
    transform: none;
    border: 0;
    border-radius: 1px 4px 1px 1px;
    background: currentColor;
    opacity: 0.85;
    flex-shrink: 0;
}}

.reveal pre code.hljs {{
    background: transparent;
    color: var(--meryu-syn-variable);
}}

.hljs-comment, .hljs-quote {{ color: var(--meryu-syn-comment); font-style: italic; }}
.hljs-punctuation {{ color: var(--meryu-syn-punctuation); }}
.hljs-operator {{ color: var(--meryu-syn-operator); }}
.hljs-keyword, .hljs-selector-tag, .hljs-doctag, .hljs-meta .hljs-keyword {{ color: var(--meryu-syn-keyword); font-weight: 600; }}
.hljs-tag, .hljs-name {{ color: var(--meryu-syn-tag); }}
.hljs-title, .hljs-title.function_, .hljs-section, .hljs-selector-id {{ color: var(--meryu-syn-function); font-weight: 600; }}
.hljs-title.class_, .hljs-type, .hljs-class .hljs-title {{ color: var(--meryu-syn-className); }}
.hljs-built_in, .hljs-builtin-name {{ color: var(--meryu-syn-builtin); }}
.hljs-string, .hljs-selector-attr, .hljs-template-tag {{ color: var(--meryu-syn-string); }}
.hljs-number, .hljs-literal, .hljs-symbol, .hljs-bullet {{ color: var(--meryu-syn-number); }}
.hljs-regexp {{ color: var(--meryu-syn-regex); }}
.hljs-attr, .hljs-attribute, .hljs-meta {{ color: var(--meryu-syn-attrName); }}
.hljs-property, .hljs-params, .hljs-variable.language_ {{ color: var(--meryu-syn-property); }}
.hljs-variable, .hljs-template-variable, .hljs-subst {{ color: var(--meryu-syn-variable); }}
.hljs-addition {{ color: var(--meryu-syn-inserted); background: var(--meryu-ok-bg); }}
.hljs-deletion {{ color: var(--meryu-syn-deleted); background: var(--meryu-bad-bg); }}

.reveal pre code table.hljs-ln {{ margin: 0; border: 0; width: 100%; font-size: inherit; }}
.reveal pre code table.hljs-ln td {{ padding: 1px 0; border: 0; color: inherit; }}
.reveal pre code table.hljs-ln td.hljs-ln-numbers {{
    padding-right: 14px;
    text-align: right;
    color: var(--meryu-dim);
    border-right: 1px solid var(--meryu-seam);
    user-select: none;
    width: 32px;
}}
.reveal pre code table.hljs-ln td.hljs-ln-code {{ padding-left: 14px; }}
.reveal pre code.has-highlights tr:not(.highlight-line) {{ opacity: 0.84; transition: opacity 200ms var(--meryu-ease-out); }}
.reveal pre code.has-highlights tr.highlight-line {{
    background: linear-gradient(90deg, color-mix(in srgb, var(--meryu-gold-pin) 12%, transparent) 0%, color-mix(in srgb, var(--meryu-optic) 5%, transparent) 55%, transparent 96%);
}}
.reveal pre code.has-highlights tr.highlight-line td.hljs-ln-numbers {{
    color: var(--meryu-gold-pin);
    font-weight: 600;
    border-right-color: color-mix(in srgb, var(--meryu-gold-pin) 68%, transparent);
}}

/* 构件七：无框图志画版留白展陈（figure.plate-mount —— 承袭 folio.css，以安静留白与题注细丝托图，零瞄准卡角） */
.reveal figure.plate-mount {{
    position: relative;
    margin: 0 auto;
    padding: 12px 16px 10px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 14px;
    border: 0;
    box-shadow: none;
    background: radial-gradient(60% 68% at 50% 45%, color-mix(in srgb, var(--meryu-card) 62%, transparent) 0%, transparent 100%);
}}

.reveal figure.plate-mount figcaption {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding-top: 20px;
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: var(--meryu-text-sm);
    letter-spacing: 0.04em;
    color: var(--meryu-ink-faint);
    background: var(--meryu-skim-svg) center top / min(360px, 100%) 16px no-repeat;
}}

.reveal figure.plate-mount figcaption::before,
.reveal figure.plate-mount figcaption::after {{
    display: none;
}}

.reveal figure.plate-mount figcaption::after {{
    display: none;
}}

/* 双联图版展陈与中轴发丝分界（零外框、零子框） */
.reveal figure.plate-mount.is-dual {{
    width: 100%;
    align-items: stretch;
    gap: 14px;
    padding: 10px 8px 8px;
    box-sizing: border-box;
}}

.reveal figure.plate-mount.is-dual figcaption {{
    align-self: center;
}}

.plate-pair {{
    position: relative;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 32px;
    width: 100%;
    align-items: stretch;
    background: linear-gradient(180deg, transparent 10%, var(--meryu-rule) 30%, var(--meryu-rule) 70%, transparent 90%) center center / 1px 100% no-repeat;
}}

.plate-sub {{
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 4px 10px 8px;
    background: none;
    border: 0;
    box-shadow: none;
    box-sizing: border-box;
}}

.plate-sub::before {{
    display: none;
}}

.plate-sub svg,
.plate-sub img {{
    display: block;
    width: 100%;
    height: auto;
    max-height: 290px;
    object-fit: contain;
}}

.plate-subcap {{
    font-family: var(--meryu-font-serif);
    font-size: 15.5px;
    letter-spacing: 0.03em;
    color: var(--meryu-ink-soft);
    text-align: center;
}}

.plate-callout {{
    position: relative;
    width: 100%;
    padding: 10px 16px 10px 28px;
    font-size: 16.5px;
    line-height: 1.54;
    color: var(--meryu-ink-soft);
    background: linear-gradient(90deg, color-mix(in srgb, var(--meryu-gold-pin) 7%, var(--meryu-paper)) 0%, transparent 82%);
    border: 0;
    border-top: 1px solid color-mix(in srgb, var(--meryu-etch) 22%, transparent);
    box-sizing: border-box;
}}

.plate-callout strong {{
    color: var(--meryu-line);
    font-family: var(--meryu-font-serif);
    font-weight: 600;
}}

.plate-callout::before {{
    content: "";
    position: absolute;
    left: 8px;
    top: 50%;
    width: 12px;
    height: 12px;
    transform: translateY(-50%);
    background: var(--meryu-pip-gold-svg) center / contain no-repeat;
    pointer-events: none;
}}

/* ---------- 3B. Batch A 新增精雕内容组件与微元素 ---------- */

/* 构件八：双联对照页（.diptych —— 两翼零底盒留白，中央 23.5° 斜倾子午枢纽一轴分两界） */
.diptych {{
    position: relative;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 28px;
    width: 100%;
    align-items: stretch;
}}

.diptych:has(> .diptych-axis) {{
    grid-template-columns: minmax(0, 1fr) 56px minmax(0, 1fr);
    gap: 10px;
}}

.diptych-pane {{
    position: relative;
    padding: 12px 18px 14px 12px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    box-sizing: border-box;
}}

.diptych-pane::before,
.diptych-pane::after {{
    display: none;
}}

.diptych-pane.is-prior {{
    background: none;
    border: 0;
}}

.diptych-pane.is-prior ul > li::before {{
    background-image: var(--meryu-bullet-seal-svg);
}}

.diptych-pane.is-ours {{
    background: radial-gradient(70% 80% at 18% 24%, color-mix(in srgb, var(--meryu-card) 42%, transparent) 0%, transparent 100%);
    border: 0;
    box-shadow: none;
}}

.diptych-head {{
    position: relative;
    display: flex;
    flex-direction: column;
    gap: 3px;
    padding-bottom: 18px;
    margin-bottom: 4px;
    border-bottom: 0;
}}

.diptych-head::after {{
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 18px;
    background: var(--meryu-diptych-ours-rule-svg) left center / 100% 18px no-repeat;
    pointer-events: none;
}}

.diptych-pane.is-prior .diptych-head {{
    border-image: none;
}}

.diptych-pane.is-prior .diptych-head::after {{
    background-image: var(--meryu-diptych-prior-rule-svg);
}}

.diptych-label {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: 15px;
    font-weight: 600;
    letter-spacing: 0.06em;
    color: var(--meryu-ink-faint);
}}

.diptych-pane.is-prior .diptych-label {{
    color: var(--meryu-seal);
}}

.diptych-pane.is-ours .diptych-label {{
    color: var(--meryu-optic-ink);
}}

.diptych-title {{
    font-family: var(--meryu-font-serif);
    font-size: 22.5px;
    font-weight: 600;
    line-height: 1.3;
    letter-spacing: 0.03em;
    color: var(--meryu-ink);
    margin: 0;
}}

.diptych-pane.is-ours .diptych-title {{
    color: var(--meryu-line);
}}

.diptych-pane p,
.diptych-pane ul li,
.diptych-pane ol li {{
    font-size: 18.5px;
    line-height: 1.58;
}}

.diptych-axis {{
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 150px;
    background: var(--meryu-diptych-axis-svg) no-repeat center / 56px 100%;
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: 14px;
    color: var(--meryu-gold-pin);
    pointer-events: none;
}}

/* 构件九：古典天文专著铜版夹轨命题排印（.theorem —— 左右敞开留白，精细双折眉线 + 星座底轨 Q.E.D.） */
.theorem {{
    position: relative;
    margin: 12px 0 14px;
    padding: 10px 8px 34px 4px;
    background: none;
    border: 0;
    box-shadow: none;
    box-sizing: border-box;
}}

.theorem::before {{
    display: none;
}}

/* 底部星座连线底轨 + 右下同心虚环证毕星印（Q.E.D.） */
.theorem::after {{
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 28px;
    background: var(--meryu-theorem-foot-svg) right center / 100% 28px no-repeat;
    pointer-events: none;
}}

.theorem-badge {{
    position: static;
    display: flex;
    width: 100%;
    align-items: center;
    gap: 10px;
    padding: 0;
    margin-bottom: 8px;
    background: none;
    border: 0;
    clip-path: none;
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: 15.5px;
    font-weight: 600;
    letter-spacing: 0.12em;
    color: var(--meryu-gold-pin);
}}

.theorem-badge::before {{
    content: "";
    width: 10px;
    height: 10px;
    background: var(--meryu-pip-gold-svg) no-repeat center / contain;
    flex-shrink: 0;
}}

.theorem-badge::after {{
    content: "";
    flex: 1;
    height: 18px;
    background: var(--meryu-theorem-head-svg) left center / 100% 18px no-repeat;
}}

.theorem-title {{
    font-family: var(--meryu-font-serif);
    font-size: 23px;
    font-weight: 600;
    line-height: 1.32;
    letter-spacing: 0.02em;
    color: var(--meryu-ink);
    margin: 2px 0 10px;
}}

.theorem-body {{
    padding-left: 0;
    border-left: 0;
    font-family: var(--meryu-font-serif);
    font-size: 20px;
    line-height: 1.64;
    color: var(--meryu-ink-soft);
}}

.theorem-body p {{
    font-family: var(--meryu-font-serif);
    font-size: 20px;
    line-height: 1.62;
    color: var(--meryu-ink-soft);
    margin: 0 0 8px;
}}

.theorem-body p:last-child {{
    margin-bottom: 0;
}}

.theorem-note {{
    position: relative;
    margin-top: 14px;
    padding: 10px 26px 0 0;
    font-size: 15.5px;
    line-height: 1.52;
    color: var(--meryu-ink-faint);
}}

.theorem-note::before {{
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 1px;
    background: repeating-linear-gradient(90deg, color-mix(in srgb, var(--meryu-etch) 42%, transparent) 0 3px, transparent 3px 9px);
}}

/* 构件十：纵向星轨编年/推导脊（.chronicle）—— 居中双声部子午铅垂线 + 完整罗马序号 + 醒灯斜环 */
.chronicle {{
    position: relative;
    display: flex;
    flex-direction: column;
    gap: 15px;
    padding: 6px 0;
}}

.chronicle::before {{
    content: "";
    position: absolute;
    left: 17.5px;
    top: 12px;
    bottom: 12px;
    width: 1.2px;
    background: linear-gradient(180deg, transparent, var(--meryu-silver) 10%, var(--meryu-gold-pin) 50%, var(--meryu-silver) 90%, transparent);
    opacity: 0.62;
    z-index: 0;
}}

.chronicle::after {{
    content: "";
    position: absolute;
    left: 22px;
    top: 22px;
    bottom: 22px;
    width: 0.8px;
    background: linear-gradient(180deg, transparent, var(--meryu-silver-soft) 16%, var(--meryu-silver-soft) 84%, transparent);
    opacity: 0.38;
    z-index: 0;
}}

.chronicle-item {{
    position: relative;
    z-index: 1;
    display: grid;
    grid-template-columns: 36px minmax(0, 1fr);
    gap: 18px;
    align-items: start;
}}

.chronicle-pin {{
    position: relative;
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: var(--meryu-paper);
    border: 1px solid color-mix(in srgb, var(--meryu-silver) 50%, transparent);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: var(--meryu-font-serif);
    font-weight: 600;
    font-size: 15px;
    color: var(--meryu-ink-soft);
    box-shadow: none;
    flex-shrink: 0;
}}

.chronicle-item:is(.is-active, .current-fragment) .chronicle-pin {{
    border-color: var(--meryu-gold-pin);
    color: var(--meryu-gold-pin);
    font-weight: 700;
    background: var(--meryu-card);
    box-shadow: none;
}}

.chronicle-item:is(.is-active, .current-fragment) .chronicle-pin::after {{
    content: "";
    position: absolute;
    inset: -6px;
    background: var(--meryu-orbit-halo-svg) no-repeat center / contain;
    pointer-events: none;
}}

.chronicle-content {{
    display: flex;
    flex-direction: column;
    gap: 4px;
    padding: 4px 12px 5px 0;
}}

.chronicle-item.fragment .chronicle-content {{ padding-bottom: 18px; }}
.chronicle-item:is(.is-active, .current-fragment) .chronicle-content {{
    padding: 4px 12px 18px 0;
    background:
        var(--meryu-pluck-svg) left bottom / min(220px, 78%) 12px no-repeat;
    border: 0;
    box-shadow: none;
}}

.chronicle-title {{
    font-family: var(--meryu-font-serif);
    font-size: 20px;
    font-weight: 600;
    line-height: 1.32;
    color: var(--meryu-ink);
}}

.chronicle-item:is(.is-active, .current-fragment) .chronicle-title {{
    color: var(--meryu-line);
}}

.chronicle-desc {{
    font-size: var(--meryu-text-sm);
    line-height: 1.5;
    color: var(--meryu-ink-soft);
}}

/* 构件十一：水痕流光量尺（.vernier-bars —— 单根底发丝配挑锋羽尖，彻底告别旋转方框滑块） */
.vernier-bars {{
    display: flex;
    flex-direction: column;
    gap: 12px;
    width: 100%;
    padding: 6px 0;
}}

.vernier-row {{
    display: grid;
    grid-template-columns: minmax(0, 29%) minmax(0, 1fr) minmax(115px, 20%);
    align-items: center;
    gap: 16px;
    padding: 6px 10px;
    box-sizing: border-box;
}}

.vernier-label {{
    position: relative;
    font-size: 19px;
    overflow-wrap: anywhere;
    color: var(--meryu-ink-soft);
}}

.vernier-track {{
    position: relative;
    height: 20px;
    background:
        linear-gradient(180deg, color-mix(in srgb, var(--meryu-silver) 58%, transparent), color-mix(in srgb, var(--meryu-silver) 58%, transparent)) left 4px / 1px 12px no-repeat,
        repeating-linear-gradient(90deg, color-mix(in srgb, var(--meryu-silver-soft) 28%, transparent) 0 2px, transparent 2px 7px) left 10px / 100% 1px no-repeat;
    border: 0;
    box-shadow: none;
    overflow: visible;
}}

.vernier-track::after {{
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    top: 15px;
    height: 4px;
    pointer-events: none;
    background-image:
        repeating-linear-gradient(90deg, color-mix(in srgb, var(--meryu-silver-soft) 34%, transparent) 0 1px, transparent 1px 25%);
}}

.vernier-fill {{
    position: absolute;
    left: 0;
    top: 9px;
    height: 2.2px;
    width: clamp(0%, var(--pct, 50%), 100%);
    background: linear-gradient(90deg, color-mix(in srgb, var(--meryu-silver) 28%, transparent), color-mix(in srgb, var(--meryu-etch) 78%, transparent));
    border-radius: 0;
    box-sizing: border-box;
    transition: width 260ms var(--meryu-ease-out);
}}

.vernier-fill::after {{
    content: "";
    position: absolute;
    right: -10px;
    top: -9px;
    width: 20px;
    height: 20px;
    transform: none;
    border: 0;
    background: var(--meryu-vernier-tip-silver-svg) no-repeat center / contain;
}}

.vernier-val {{
    font-family: var(--meryu-font-mono);
    font-size: 18px;
    font-variant-numeric: tabular-nums;
    text-align: right;
    color: var(--meryu-ink-soft);
    white-space: nowrap;
}}

.vernier-row.is-baseline .vernier-fill {{
    background: linear-gradient(90deg, var(--meryu-silver), var(--meryu-line));
}}

.vernier-row.is-current {{
    background: none;
    box-shadow: none;
    border: 0;
}}

.vernier-row.is-current .vernier-label {{
    padding-left: 20px;
    color: var(--meryu-ink);
    font-weight: 600;
}}

.vernier-row.is-current .vernier-label::before {{
    content: "";
    position: absolute;
    left: 0;
    top: 50%;
    width: 12px;
    height: 12px;
    transform: translateY(-50%);
    background: var(--meryu-pip-gold-svg) no-repeat center / contain;
}}

.vernier-row.is-current .vernier-track {{
    background:
        linear-gradient(180deg, var(--meryu-gold-pin), var(--meryu-gold-pin)) left 3px / 1.4px 14px no-repeat,
        repeating-linear-gradient(90deg, color-mix(in srgb, var(--meryu-gold-pin) 44%, transparent) 0 2px, transparent 2px 7px) left 10px / 100% 1px no-repeat;
}}

.vernier-row.is-current .vernier-fill {{
    height: 4px;
    top: 8px;
    background: linear-gradient(90deg, var(--meryu-gold-pin) 0%, var(--meryu-optic-ink) 64%, var(--meryu-gold-pin) 100%);
    box-shadow: 0 3px 0 -1px color-mix(in srgb, var(--meryu-optic) 32%, transparent);
}}

.vernier-row.is-current .vernier-fill::after {{
    width: 22px;
    height: 22px;
    right: -11px;
    top: -9.8px;
    border: 0;
    background: var(--meryu-vernier-tip-gold-svg) no-repeat center / contain;
    box-shadow: none;
}}

.vernier-row.is-current .vernier-val {{
    color: var(--meryu-optic-ink);
    font-weight: 600;
}}

.vernier-row.is-overflow .vernier-track {{
    background:
        linear-gradient(180deg, var(--meryu-seal), var(--meryu-seal)) left 4px / 1.2px 12px no-repeat,
        repeating-linear-gradient(90deg, color-mix(in srgb, var(--meryu-seal) 38%, transparent) 0 2px, transparent 2px 7px) left 10px / 100% 1px no-repeat;
}}

.vernier-row.is-overflow .vernier-fill {{
    height: 2.2px;
    top: 9px;
    background: repeating-linear-gradient(90deg, var(--meryu-seal) 0 8px, transparent 8px 13px);
}}

.vernier-row.is-overflow .vernier-fill::after {{
    border: 0;
    background: var(--meryu-vernier-tip-seal-svg) no-repeat center / contain;
}}

.vernier-row.is-overflow .vernier-val {{
    color: var(--meryu-seal);
    font-weight: 600;
}}

/* 构件十二：古典星图志四象限天区（.quadrant —— 掠天大圆弧与局部观测断弧，零雷达准星） */
.quadrant {{
    position: relative;
    width: 100%;
    display: flex;
    flex-direction: column;
    gap: 8px;
}}

.quadrant-stage {{
    position: relative;
    width: 100%;
    height: 348px;
    background:
        var(--meryu-quadrant-reticle-svg) no-repeat center / 100% 100%,
        radial-gradient(38% 46% at 74% 24%, color-mix(in srgb, var(--meryu-optic) 9%, transparent), transparent 78%),
        radial-gradient(54% 68% at 50% 50%, color-mix(in srgb, var(--meryu-card) 72%, transparent) 0%, transparent 92%);
    border: 0;
    box-shadow: none;
    overflow: visible;
    box-sizing: border-box;
}}

.quadrant-stage::before {{
    display: none;
}}

.quadrant-axis-x {{
    position: absolute;
    right: 22px;
    top: calc(50% + 9px);
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: 14px;
    letter-spacing: 0.04em;
    color: var(--meryu-ink-faint);
    pointer-events: none;
    z-index: 2;
}}

.quadrant-axis-y {{
    position: absolute;
    left: calc(50% + 12px);
    top: 8px;
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: 14px;
    letter-spacing: 0.04em;
    color: var(--meryu-ink-faint);
    pointer-events: none;
    z-index: 2;
}}

.quadrant-zone {{
    position: absolute;
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: 14.5px;
    letter-spacing: 0.05em;
    color: var(--meryu-ink-faint);
    padding: 2px 6px;
    pointer-events: none;
    z-index: 2;
}}

.quadrant-zone.is-tl {{ top: 14px; left: 24px; }}
.quadrant-zone.is-tr {{
    top: 12px;
    right: 24px;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-style: italic;
    color: var(--meryu-optic-ink);
    font-weight: 600;
    padding: 2px 4px 4px;
    background: linear-gradient(90deg, var(--meryu-gold-pin), transparent 92%) left bottom / 100% 1px no-repeat;
    border: 0;
}}
.quadrant-zone.is-tr::before {{
    content: "";
    width: 10px;
    height: 10px;
    background: var(--meryu-pip-gold-svg) no-repeat center / contain;
    border: 0;
    transform: none;
    flex-shrink: 0;
}}
.quadrant-zone.is-bl {{ bottom: 14px; left: 24px; }}
.quadrant-zone.is-br {{ bottom: 14px; right: 24px; }}

.quadrant-point {{
    position: absolute;
    left: var(--x, 50%);
    bottom: var(--y, 50%);
    transform: translate(-50%, 50%);
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    gap: 3px;
    z-index: 3;
}}

.quadrant-dot {{
    position: relative;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: var(--meryu-paper);
    border: 1.25px solid var(--meryu-silver);
    box-shadow: none;
    flex-shrink: 0;
}}

.quadrant-tag {{
    font-family: var(--meryu-font-serif);
    font-size: 15px;
    line-height: 1.26;
    white-space: nowrap;
    color: var(--meryu-ink-soft);
    background: radial-gradient(65% 90% at 50% 50%, color-mix(in srgb, var(--meryu-paper) 88%, transparent), transparent 100%);
    padding: 1px 8px 3px;
    border: 0;
}}

.quadrant-point.is-ours {{
    z-index: 4;
}}

.quadrant-point.is-ours .quadrant-dot {{
    position: relative;
    width: 28px;
    height: 28px;
    border: 0;
    background: var(--meryu-quadrant-star-svg) no-repeat center / contain;
    box-shadow: none;
    filter: none;
}}

.quadrant-point.is-ours .quadrant-dot::before {{
    display: none;
}}

.quadrant-point.is-ours .quadrant-tag {{
    color: var(--meryu-ink);
    font-weight: 600;
    padding: 1px 10px 4px;
    background:
        linear-gradient(90deg, transparent, var(--meryu-gold-pin) 50%, transparent) center bottom / 88% 1px no-repeat,
        radial-gradient(68% 95% at 50% 50%, color-mix(in srgb, var(--meryu-card) 86%, transparent), transparent 100%);
    border: 0;
    box-shadow: none;
}}

/* 构件十三：星轨引线式结构图解（.diagram-frame —— 遵循 scenarios.md「细引线连等宽标签，星芒标关键节点，箭头只表方向」） */
.diagram-frame {{
    position: relative;
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding: 8px 10px 6px;
    background: radial-gradient(58% 68% at 50% 45%, color-mix(in srgb, var(--meryu-card) 64%, transparent) 0%, transparent 100%);
    border: 0;
    box-shadow: none;
    box-sizing: border-box;
}}

.diagram-frame::before {{
    display: none;
}}

svg.meryu-diagram {{
    display: block;
    width: 100%;
    height: auto;
    overflow: visible;
}}

.meryu-diagram .diag-group {{
    fill: color-mix(in srgb, var(--meryu-card) 58%, transparent);
    stroke: none;
}}

.meryu-diagram text {{
    fill: var(--meryu-ink);
    stroke: none;
    font-family: var(--meryu-font-serif);
    font-size: 16px;
    font-weight: 600;
}}

.meryu-diagram .diag-group-title {{
    fill: var(--meryu-gold-pin);
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: 14.5px;
    font-weight: 600;
    letter-spacing: 0.06em;
}}

.meryu-diagram rect.diag-node,
.meryu-diagram polygon.diag-node,
.meryu-diagram path.diag-node,
.meryu-diagram circle.diag-node,
.meryu-diagram .diag-node > rect,
.meryu-diagram .diag-node > polygon,
.meryu-diagram .diag-node > path {{
    fill: color-mix(in srgb, var(--meryu-card) 72%, transparent);
    stroke: none;
}}

.meryu-diagram rect.diag-node.is-ours,
.meryu-diagram polygon.diag-node.is-ours,
.meryu-diagram path.diag-node.is-ours,
.meryu-diagram .diag-node.is-ours > rect:first-of-type,
.meryu-diagram .diag-node.is-ours > polygon:first-of-type,
.meryu-diagram .diag-node.is-ours > path:first-of-type {{
    fill: color-mix(in srgb, var(--meryu-optic) 10%, transparent);
    stroke: none;
    filter: none;
}}

.meryu-diagram .diag-node.is-ours > rect:nth-of-type(2),
.meryu-diagram .diag-node.is-ours > polygon:nth-of-type(2),
.meryu-diagram .diag-node.is-ours > path:nth-of-type(2) {{
    fill: var(--meryu-gold-pin);
    stroke: none;
}}

.meryu-diagram .diag-node.is-ours > text:first-of-type {{
    fill: var(--meryu-line);
}}

.meryu-diagram rect.diag-node.is-muted,
.meryu-diagram polygon.diag-node.is-muted,
.meryu-diagram path.diag-node.is-muted,
.meryu-diagram .diag-node.is-muted > rect {{
    fill: none;
    stroke: none;
    opacity: 1;
}}

.meryu-diagram .diag-node.is-muted text {{
    fill: var(--meryu-ink-soft);
}}

.meryu-diagram .diag-edge {{
    fill: none;
    stroke: var(--meryu-silver);
    stroke-width: 1.65;
    stroke-linecap: round;
    stroke-linejoin: round;
}}

.meryu-diagram .diag-edge-active {{
    fill: none;
    stroke: var(--meryu-optic-ink);
    stroke-width: 2;
    stroke-linecap: round;
    stroke-linejoin: round;
}}

.meryu-diagram .diag-port {{
    fill: var(--meryu-gold-pin);
    stroke: none;
}}

.meryu-diagram .diag-label {{
    fill: var(--meryu-ink-soft);
    stroke: none;
    font-family: var(--meryu-font-mono);
    font-size: 12.5px;
    font-weight: 400;
}}

.meryu-diagram .diag-node.is-muted .diag-label,
.meryu-diagram .diag-label.is-muted {{
    fill: var(--meryu-ink-faint);
}}

.diagram-legend {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: center;
    gap: 20px;
    padding-top: 8px;
    border-top: 1px solid transparent;
    border-image: linear-gradient(90deg, transparent, var(--meryu-rule) 24%, var(--meryu-rule) 76%, transparent) 1;
    font-family: var(--meryu-font-serif);
    font-size: 14.5px;
    color: var(--meryu-ink-faint);
}}

.legend-item {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
}}

.legend-swatch {{
    display: inline-block;
    width: 9px;
    height: 9px;
    border-radius: 50%;
    border: 1.15px solid var(--meryu-silver);
    box-sizing: border-box;
}}

.legend-swatch.is-muted {{
    background: transparent;
    border-color: var(--meryu-silver);
    border-style: solid;
}}

.legend-swatch.is-ours {{
    width: 12px;
    height: 12px;
    border-radius: 0;
    transform: none;
    background: var(--meryu-pip-gold-svg) no-repeat center / contain;
    border: 0;
    box-shadow: none;
}}

.legend-swatch.is-flow {{
    width: 22px;
    height: 1.5px;
    border-radius: 0;
    border: 0;
    background: linear-gradient(90deg, var(--meryu-gold-pin), var(--meryu-optic-ink));
}}

/* 微元素：页底注脚轨（.footnote-rail）、附录跳转八角徽章（a.backup-ref）、刻面键帽（kbd） */
.footnote-rail {{
    position: relative;
    margin-top: auto;
    padding-top: 9px;
    font-family: var(--meryu-font-serif);
    font-size: 14px;
    line-height: 1.48;
    letter-spacing: 0.02em;
    color: var(--meryu-ink-faint);
    flex-shrink: 0;
}}

.footnote-rail::before {{
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: min(260px, 42%);
    height: 1px;
    background: linear-gradient(90deg, var(--meryu-gold-pin), var(--meryu-plaque-outer) 52%, transparent);
}}

.takeaway + .footnote-rail {{
    margin-top: 10px;
}}

.reveal a.backup-ref {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 2px 6px 4px 2px;
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: 16px;
    font-weight: 600;
    letter-spacing: 0.04em;
    color: var(--meryu-optic-ink);
    text-decoration: none;
    background: linear-gradient(90deg, color-mix(in srgb, var(--meryu-optic-ink) 58%, transparent), transparent 95%) left bottom / 100% 1px no-repeat;
    border: 0;
    clip-path: none;
    transition: color 160ms var(--meryu-ease-out), background-image 160ms var(--meryu-ease-out);
    vertical-align: middle;
}}

.reveal a.backup-ref::before {{
    content: "";
    width: 12px;
    height: 12px;
    flex-shrink: 0;
    background: var(--meryu-pip-optic-svg) no-repeat center / contain;
}}

.reveal a.backup-ref:hover {{
    color: var(--meryu-gold-pin);
    border: 0;
    background: linear-gradient(90deg, var(--meryu-gold-pin), transparent 95%) left bottom / 100% 1px no-repeat;
}}

.reveal a.backup-ref:hover::before {{
    background-image: var(--meryu-pip-gold-svg);
}}

.reveal kbd {{
    display: inline-block;
    padding: 0.08em 0.46em 0.12em;
    font-family: var(--meryu-font-mono);
    font-size: 0.78em;
    line-height: 1.3;
    color: var(--meryu-ink);
    background: var(--meryu-well);
    border: 1px solid var(--meryu-plaque-outer);
    border-bottom-width: 2px;
    border-bottom-color: color-mix(in srgb, var(--meryu-etch) 55%, transparent);
    border-radius: 3px;
    box-shadow: inset 0 1px 0 color-mix(in srgb, var(--meryu-paper) 55%, transparent);
    vertical-align: 0.06em;
}}

/* ---------- 4. 四类通用页面体裁 ---------- */

/* (A) M03 大尺度天球掠弧书扉（左黄金位题名组 + 单点醒灯天球交点） */
.reveal .slides > section[data-variant="cover"]:not([hidden]):not(.stack),
.reveal .slides > section > section[data-variant="cover"]:not([hidden]):not(.stack),
.reveal .slides section[data-variant="cover"] {{
    justify-content: flex-start;
    padding: 84px 108px 72px;
    background: var(--meryu-cover-bg);
}}

.meryu-cover-astrolabe {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    color: var(--meryu-astrolabe-color);
    pointer-events: none;
    opacity: var(--meryu-astrolabe-opacity);
    z-index: 0;
}}

.meryu-cover-top,
.meryu-cover-main,
.meryu-cover-bottom {{
    position: relative;
    z-index: 2;
}}

.meryu-cover-top {{
    margin-top: auto;
    margin-bottom: 26px;
}}

.meryu-brand-lockup {{
    display: inline-flex;
    align-items: center;
    gap: 12px;
}}

.meryu-brand-mark {{
    width: 38px;
    height: 38px;
    color: var(--meryu-gold-pin);
    --accent: var(--meryu-optic);
}}

.meryu-brand-word {{
    height: 28px;
    width: auto;
    color: var(--meryu-ink);
    --accent: var(--meryu-optic);
}}

.meryu-cover-top .meryu-brand-mark {{
    width: 28px;
    height: 28px;
}}

.meryu-cover-top .meryu-brand-word {{
    height: 22px;
}}

.meryu-cover-main {{
    max-width: 850px;
    margin: 0 0 auto;
    padding-bottom: 40px;
}}

.meryu-cover-main [data-folio-rule] {{
    display: none !important;
}}

.meryu-cover-main h1 {{
    font-size: 62px;
    line-height: 1.18;
    letter-spacing: 0.03em;
    text-wrap: balance;
    margin-bottom: 0;
}}

.meryu-cover-subtitle {{
    position: relative;
    font-family: var(--meryu-font-serif);
    font-size: 24px;
    line-height: 1.58;
    color: var(--meryu-ink-soft);
    max-width: 31em;
    padding-top: 28px;
    margin: 16px 0 0;
}}

.meryu-cover-subtitle::before {{
    content: "";
    position: absolute;
    left: 0;
    top: 4px;
    width: 360px;
    height: 16px;
    background: var(--meryu-cover-lead-svg) no-repeat left center / 360px 16px;
    pointer-events: none;
}}

.meryu-cover-bottom {{
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    padding-top: 12px;
    border: 0;
    font-family: var(--meryu-font-serif);
    font-size: 16.5px;
    color: var(--meryu-ink-faint);
}}

.meryu-cover-bottom > :first-child {{
    display: inline-flex;
    align-items: center;
    gap: 12px;
}}

.meryu-cover-bottom > :first-child::before {{
    content: "";
    display: inline-block;
    width: 20px;
    height: 0.9px;
    background: linear-gradient(90deg, var(--meryu-gold-pin), color-mix(in srgb, var(--meryu-etch) 45%, transparent));
    flex-shrink: 0;
}}

.meryu-epigraph {{
    font-family: var(--meryu-font-serif);
    font-style: italic;
    letter-spacing: 0.03em;
    color: var(--meryu-gold-pin);
}}

/* (B) M05 开襟双层叠襟露衬 + 跨襟一笔引章名（锚定 y = 396） */
.meryu-section-wing {{
    position: absolute;
    inset: 0;
    background:
        var(--meryu-wing-mist),
        radial-gradient(460px circle at 24% 44%, var(--meryu-wing-glow), transparent 68%),
        linear-gradient(154deg, var(--meryu-wing-bg) 0%, var(--meryu-wing-bg-mid) 54%, var(--meryu-wing-bg-end) 100%);
    clip-path: polygon(0 0, var(--meryu-slash-top) 0, var(--meryu-slash-bot) 100%, 0 100%);
    z-index: 0;
}}

.meryu-section-seam {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 1;
}}

.meryu-section-left {{
    position: relative;
    z-index: 2;
    height: 100%;
    padding: 0 96px 84px 88px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: flex-start;
    box-sizing: border-box;
}}

.meryu-section-num {{
    position: relative;
    font-family: var(--meryu-font-serif);
    font-size: 108px;
    font-weight: 500;
    font-style: italic;
    line-height: 1;
    color: var(--meryu-wing-num);
    padding-left: 4px;
    text-shadow: var(--meryu-wing-num-shadow);
}}

/* 章号背后外粗内细双层偏心星轨弧 */
.meryu-section-num::before {{
    content: "";
    position: absolute;
    left: -36px;
    top: 50%;
    width: 156px;
    height: 156px;
    transform: translateY(-50%) rotate(-18deg);
    border-radius: 50%;
    border: 1.25px solid var(--meryu-wing-ring);
    border-right-color: transparent;
    border-bottom-color: transparent;
    box-shadow: inset 6px 6px 0 -5px color-mix(in srgb, var(--meryu-wing-ring) 55%, transparent);
    pointer-events: none;
}}

.meryu-section-ornament {{
    width: 236px;
    max-width: 236px;
    max-height: 152px;
    margin-top: 24px;
    opacity: 0.92;
    --meryu-folio-gold: var(--meryu-wing-folio-gold);
    --meryu-folio-ink: var(--meryu-wing-folio-ink);
    --meryu-folio-guide: var(--meryu-wing-folio-guide);
    --meryu-folio-optic: var(--meryu-wing-folio-optic);
}}

/* 右栏以 396px 精确锁死跨襟水平托线：h2 稳落其上，导语 p 稳落其下 */
.meryu-section-right {{
    position: relative;
    z-index: 2;
    height: 100%;
    padding: 0 104px 0 52px;
    display: grid;
    grid-template-rows: 396px auto 1fr;
    align-content: stretch;
    box-sizing: border-box;
}}

.meryu-section-right h2 {{
    grid-row: 1;
    align-self: end;
    font-size: 54px;
    line-height: 1.18;
    letter-spacing: 0.04em;
    margin: 0 0 18px;
}}

.meryu-section-right p {{
    grid-row: 2;
    align-self: start;
    font-family: var(--meryu-font-serif);
    font-size: 23.5px;
    line-height: 1.66;
    color: var(--meryu-ink-soft);
    max-width: 26em;
    margin: 22px 0 0;
}}

.meryu-section-right [data-folio-rule] {{
    display: none !important;
}}

/* (C) M08 Folio 博物志三尺度插画装帧页 */
.reveal .slides section[data-variant="folio"] {{
    justify-content: center;
    padding: 82px 104px 86px;
}}

.reveal .slides section[data-variant="folio"] h2 {{
    font-size: 42px;
    line-height: 1.24;
    letter-spacing: 0.03em;
    text-wrap: balance;
    margin: 0 0 6px;
}}

.reveal .slides section[data-variant="folio"] figure.plate-mount {{
    min-height: 260px;
    justify-content: center;
}}

/* (D) M04 星图铜版书目 + 醒灯玻璃签条 + 惊萤星核目录 */
.reveal .slides section[data-variant="toc"] {{
    justify-content: flex-start;
    padding: var(--meryu-pad-top) var(--meryu-pad-x) var(--meryu-pad-bottom);
}}

.reveal .slides section[data-variant="toc"] > h2:first-of-type {{
    position: relative;
    font-size: var(--meryu-text-heading);
    line-height: 1.26;
    letter-spacing: 0.03em;
    padding-bottom: 18px;
    margin-bottom: 26px;
    background-image: var(--meryu-heading-rule);
    background-repeat: no-repeat;
    background-position: left bottom;
    background-size: 100% 16px;
    flex-shrink: 0;
}}

.toc-grid {{
    display: grid;
    grid-template-columns: minmax(0, 1.42fr) minmax(0, 0.88fr);
    gap: 44px;
    align-items: center;
    flex: 1;
    min-height: 0;
    width: 100%;
}}

.toc-grid:has([data-toc-folio][hidden]),
.toc-grid:has([data-toc-folio]:empty) {{
    grid-template-columns: minmax(0, 1fr);
    max-width: 980px;
}}

.toc-list {{
    position: relative;
    display: flex;
    flex-direction: column;
    gap: 10px;
    list-style: none;
    margin: 0;
    padding: 12px 0;
}}

/* 左侧贯穿双声部星座子午线（主银青丝 + 4.5px 旁侧点刻参考虚丝） */
.toc-list::before {{
    content: "";
    position: absolute;
    left: 26px;
    top: 0;
    bottom: 0;
    width: 1.2px;
    background: linear-gradient(
        180deg,
        transparent 0%,
        color-mix(in srgb, var(--meryu-silver) 54%, transparent) 16%,
        color-mix(in srgb, var(--meryu-gold-pin) 52%, transparent) 50%,
        color-mix(in srgb, var(--meryu-silver) 54%, transparent) 84%,
        transparent 100%
    );
    pointer-events: none;
    z-index: 0;
}}

.toc-list::after {{
    content: "";
    position: absolute;
    left: 31px;
    top: 10%;
    bottom: 10%;
    width: 1px;
    background: repeating-linear-gradient(
        180deg,
        color-mix(in srgb, var(--meryu-silver-soft) 34%, transparent) 0 2px,
        transparent 2px 8px
    );
    pointer-events: none;
    z-index: 0;
}}

.toc-item,
.reveal ul.toc-list > li.toc-item,
.reveal ol.toc-list > li.toc-item {{
    position: relative;
    z-index: 1;
    display: grid;
    grid-template-columns: 68px minmax(0, 1fr);
    gap: 20px;
    align-items: baseline;
    padding: 17px 20px 17px 58px;
    margin-bottom: 0;
    border: 0;
    border-radius: 3px;
    background: transparent;
    transition: opacity 180ms var(--meryu-ease-out);
}}

/* 非激活星位：子午线上 8.5px 双圈铜版枢轴眼 */
.toc-item::before,
.reveal ul.toc-list > li.toc-item::before,
.reveal ol.toc-list > li.toc-item::before {{
    content: "";
    position: absolute;
    left: 26.6px;
    top: 50%;
    width: 8.5px;
    height: 8.5px;
    transform: translate(-50%, -50%);
    border-radius: 50%;
    background: var(--meryu-paper);
    border: 1.2px solid color-mix(in srgb, var(--meryu-silver) 72%, transparent);
    box-shadow: 0 0 0 3px var(--meryu-paper);
    pointer-events: none;
}}

/* 唯一激活态（醒灯薄玻璃签条 + 顶边 1px 棱镜内高光 + 惊萤天球星核） */
.toc-item.is-active,
.reveal ul.toc-list > li.toc-item.is-active,
.reveal ol.toc-list > li.toc-item.is-active {{
    background: linear-gradient(92deg, color-mix(in srgb, var(--meryu-card) 58%, transparent) 0%, transparent 86%);
    box-shadow: none;
}}

.toc-item.is-active::before,
.reveal ul.toc-list > li.toc-item.is-active::before,
.reveal ol.toc-list > li.toc-item.is-active::before {{
    left: 26.6px;
    top: 50%;
    width: 96px;
    height: 96px;
    border: 0;
    box-shadow: none;
    border-radius: 50%;
    background: radial-gradient(
        circle at center,
        color-mix(in srgb, var(--meryu-gold-pin) 26%, transparent) 0%,
        color-mix(in srgb, var(--meryu-optic) 13%, transparent) 38%,
        transparent 72%
    );
}}

/* 亮色目录激活态（彩绣）：去掉暗底发光圆晕与塑料白框，改用极轻纸感微托 + 淡金竖线 + 一息稀薄青水光 */
:root[data-mode="light"] .toc-item.is-active,
:root[data-mode="light"] .reveal ul.toc-list > li.toc-item.is-active,
:root[data-mode="light"] .reveal ol.toc-list > li.toc-item.is-active {{
    background: var(--meryu-toc-slip-bg);
    box-shadow: var(--meryu-toc-slip-shadow);
}}

:root[data-mode="light"] .toc-item.is-active::before,
:root[data-mode="light"] .reveal ul.toc-list > li.toc-item.is-active::before,
:root[data-mode="light"] .reveal ol.toc-list > li.toc-item.is-active::before {{
    width: 56px;
    height: 56px;
    background: radial-gradient(
        circle at center,
        rgba(82, 194, 206, 0.38) 0%,
        rgba(255, 208, 138, 0.20) 50%,
        transparent 74%
    );
}}

/* 亮色组件容器彩绣收纯：净纸底 + 局部单层稀薄水色，撤掉整面多色渐变与塑料纯白顶线（M24/M29/M30） */
:root[data-mode="light"] .reveal pre[data-lang] {{
    background: #EEF4FA;
    box-shadow: 0 8px 20px -20px rgba(24, 66, 114, 0.14);
}}

:root[data-mode="light"] .star-matrix col.is-ours {{
    background: linear-gradient(180deg, rgba(84, 194, 206, 0.16), rgba(124, 168, 218, 0.10));
}}

:root[data-mode="light"] .split-plate {{
    background: radial-gradient(ellipse 36% 74% at 76% 44%, rgba(84, 194, 206, 0.18), rgba(255, 210, 142, 0.10) 54%, transparent 74%);
}}

.toc-item.is-active::after {{
    content: "";
    position: absolute;
    left: 26.6px;
    top: 50%;
    width: 34px;
    height: 34px;
    transform: translate(-50%, -50%);
    background: var(--meryu-toc-active-svg) no-repeat center / 34px 34px;
    pointer-events: none;
}}

.toc-item.is-dim {{
    opacity: 0.52;
}}

.toc-num {{
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: 32px;
    font-weight: 500;
    line-height: 1;
    letter-spacing: 0.04em;
    color: var(--meryu-ink-faint);
}}

.toc-item.is-active .toc-num {{
    color: var(--meryu-gold-pin);
    font-weight: 600;
}}

.toc-body {{
    display: flex;
    flex-direction: column;
    gap: 6px;
    min-width: 0;
}}

.toc-title {{
    display: flex;
    align-items: baseline;
    gap: 14px;
    width: 100%;
    font-family: var(--meryu-font-serif);
    font-size: 25px;
    font-weight: 600;
    line-height: 1.3;
    letter-spacing: 0.03em;
    color: var(--meryu-ink);
}}

.toc-leader {{
    flex: 1 1 28px;
    min-width: 20px;
    height: 1px;
    border-bottom: 1.2px dotted color-mix(in srgb, var(--meryu-silver-soft) 46%, transparent);
    transform: translateY(-4px);
}}

.toc-item.is-active .toc-leader {{
    border-bottom-color: color-mix(in srgb, var(--meryu-gold-pin) 62%, transparent);
}}

.toc-plates {{
    flex-shrink: 0;
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-weight: 500;
    font-size: 15.5px;
    letter-spacing: 0.05em;
    color: var(--meryu-ink-faint);
    font-variant-numeric: tabular-nums;
}}

.toc-item.is-active .toc-plates {{
    color: var(--meryu-gold-pin);
    font-weight: 600;
}}

.toc-item.is-active .toc-title {{
    position: relative;
    color: var(--meryu-line);
    padding-bottom: 14px;
    margin-bottom: 2px;
}}

.toc-item.is-active .toc-title::after {{
    content: "";
    position: absolute;
    left: 0;
    bottom: 0;
    width: min(240px, 100%);
    height: 14px;
    background: var(--meryu-pluck-svg) left bottom / 100% 14px no-repeat;
    pointer-events: none;
}}

.toc-desc {{
    font-size: 16.5px;
    line-height: 1.5;
    color: var(--meryu-ink-soft);
}}

[data-toc-folio],
.meryu-toc-folio {{
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 100%;
    max-height: 490px;
    padding-left: 38px;
    box-sizing: border-box;
}}

[data-toc-folio]::before,
.meryu-toc-folio::before {{
    content: "";
    position: absolute;
    left: 0;
    top: 10%;
    bottom: 10%;
    width: 5px;
    background:
        linear-gradient(
            180deg,
            transparent,
            color-mix(in srgb, var(--meryu-silver) 46%, transparent) 22%,
            color-mix(in srgb, var(--meryu-gold-pin) 62%, transparent) 50%,
            color-mix(in srgb, var(--meryu-silver) 46%, transparent) 78%,
            transparent
        ) no-repeat left top / 1.15px 100%,
        linear-gradient(
            180deg,
            transparent 26%,
            color-mix(in srgb, var(--meryu-silver-soft) 34%, transparent) 44%,
            color-mix(in srgb, var(--meryu-silver-soft) 34%, transparent) 56%,
            transparent 74%
        ) no-repeat right top / 0.75px 100%;
    pointer-events: none;
}}

[data-toc-folio][hidden],
.meryu-toc-folio[hidden] {{
    display: none !important;
}}

[data-toc-folio] svg,
.meryu-toc-folio svg {{
    display: block;
    width: auto;
    max-width: 100%;
    height: auto;
    max-height: 470px;
}}

/* (E) M07 Focus 醒灯观星镜场 · 单句聚焦页（上拱单盏弦月醒灯 + 下置无星双轨止尺 + 背景极淡同心镜场） */
.reveal .slides > section[data-variant="focus"]:not([hidden]):not(.stack),
.reveal .slides > section > section[data-variant="focus"]:not([hidden]):not(.stack),
.reveal .slides section[data-variant="focus"] {{
    justify-content: center;
    align-items: center;
    text-align: center;
    padding: 82px 116px 86px;
    background:
        var(--meryu-focus-backdrop-svg) no-repeat center center / 1080px 680px,
        var(--meryu-focus-bg);
}}

.focus-wrap {{
    position: relative;
    z-index: 2;
    margin: auto;
    max-width: 1020px;
    width: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 24px;
    text-align: center;
}}

.focus-rail {{
    width: min(100%, 640px);
    height: 18px;
    flex-shrink: 0;
    background: var(--meryu-focus-rail-svg) no-repeat center / contain;
}}

.focus-rail.is-top {{
    width: min(100%, 680px);
    height: 34px;
}}

.focus-rail.is-bottom {{
    width: min(100%, 560px);
    height: 18px;
    margin-top: 4px;
}}

.focus-rail:has(svg) {{
    background: none;
}}

.focus-rail svg {{
    display: block;
    width: 100%;
    height: 100%;
}}

.focus-eyebrow {{
    display: inline-flex;
    align-items: center;
    gap: 14px;
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: 17.5px;
    letter-spacing: 0.16em;
    color: var(--meryu-gold-pin);
    margin: 0;
}}

.focus-eyebrow::before,
.focus-eyebrow::after {{
    content: "";
    width: 24px;
    height: 1px;
    background: linear-gradient(90deg, transparent, color-mix(in srgb, var(--meryu-gold-pin) 72%, transparent));
}}

.focus-eyebrow::after {{
    background: linear-gradient(90deg, color-mix(in srgb, var(--meryu-gold-pin) 72%, transparent), transparent);
}}

.focus-quote {{
    font-family: var(--meryu-font-serif);
    font-size: 42px;
    font-weight: 600;
    line-height: 1.42;
    letter-spacing: 0.03em;
    text-wrap: balance;
    color: var(--meryu-ink);
    margin: 0;
    max-width: 23em;
}}

.focus-sub {{
    font-family: var(--meryu-font-sans);
    font-size: 19.5px;
    line-height: 1.64;
    text-wrap: balance;
    color: var(--meryu-ink-soft);
    margin: 0;
    max-width: 42em;
}}

/* (F) M09 Colophon 书籍牌记与藏书印致谢尾页 */
.reveal .slides > section[data-variant="colophon"]:not([hidden]):not(.stack),
.reveal .slides > section > section[data-variant="colophon"]:not([hidden]):not(.stack),
.reveal .slides section[data-variant="colophon"] {{
    justify-content: flex-start;
    align-items: center;
    text-align: center;
    padding: 58px 104px 120px;
    background: var(--meryu-colophon-bg);
}}

.meryu-colophon-vesper {{
    position: absolute;
    left: 50%;
    bottom: -30px;
    transform: translateX(-50%);
    width: min(46%, 470px);
    height: auto;
    pointer-events: none;
    opacity: var(--meryu-vesper-opacity);
    z-index: 0;
    -webkit-mask-image:
        linear-gradient(180deg, transparent 0%, rgba(0, 0, 0, 0.28) 32%, black 58%, black 100%),
        linear-gradient(90deg, transparent 0%, black 16%, black 84%, transparent 100%);
    -webkit-mask-composite: source-in;
    mask-image:
        linear-gradient(180deg, transparent 0%, rgba(0, 0, 0, 0.28) 32%, black 58%, black 100%),
        linear-gradient(90deg, transparent 0%, black 16%, black 84%, transparent 100%);
    mask-composite: intersect;
}}

.meryu-colophon-vesper svg {{
    display: block;
    width: 100%;
    height: auto;
}}

.colophon-wrap {{
    position: relative;
    z-index: 2;
    margin: 12px auto auto;
    max-width: 1000px;
    width: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16px;
    text-align: center;
}}

.colophon-ornament,
.meryu-colophon-folio {{
    display: flex;
    align-items: center;
    justify-content: center;
    width: min(100%, 336px);
    max-height: 120px;
}}

.colophon-ornament svg,
[data-colophon-folio] svg,
.meryu-colophon-folio svg {{
    display: block;
    width: 100%;
    height: auto;
    max-height: 116px;
}}

[data-folio-corner][hidden],
[data-folio-rule][hidden],
[data-folio-plate][hidden],
[data-section-folio][hidden],
[data-colophon-folio][hidden],
.meryu-colophon-folio[hidden],
.colophon-ornament:has([data-colophon-folio][hidden]),
.colophon-ornament:has([data-colophon-folio]:empty),
.colophon-ornament[data-colophon-folio]:empty {{
    display: none !important;
}}

.colophon-title {{
    font-family: var(--meryu-font-serif);
    font-size: 44px;
    font-weight: 600;
    line-height: 1.24;
    letter-spacing: 0.05em;
    text-wrap: balance;
    color: var(--meryu-ink);
    margin: 2px 0 4px;
}}

.colophon-grid {{
    position: relative;
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 0;
    width: 100%;
    padding: 22px 10px;
    border-radius: 0;
    background:
        linear-gradient(90deg, transparent, var(--meryu-gold-pin) 24%, color-mix(in srgb, var(--meryu-silver) 58%, transparent) 50%, var(--meryu-gold-pin) 76%, transparent) left top / 100% 1.2px no-repeat,
        linear-gradient(90deg, transparent, color-mix(in srgb, var(--meryu-silver) 42%, transparent) 22%, color-mix(in srgb, var(--meryu-silver) 42%, transparent) 78%, transparent) left bottom / 100% 1px no-repeat;
    border-top: 0;
    border-bottom: 0;
    box-shadow: none;
    text-align: left;
    counter-reset: colophon-idx;
}}

.colophon-cell {{
    counter-increment: colophon-idx;
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding: 2px 22px;
    border-left: 1px dashed color-mix(in srgb, var(--meryu-silver-soft) 32%, transparent);
}}

.colophon-cell:first-child {{
    border-left: 0;
}}

.colophon-cell strong,
.colophon-cell h3 {{
    display: flex;
    align-items: baseline;
    gap: 8px;
    font-family: var(--meryu-font-serif);
    font-size: 16.5px;
    font-weight: 600;
    letter-spacing: 0.06em;
    color: var(--meryu-line);
    margin: 0;
}}

.colophon-cell strong::before,
.colophon-cell h3::before {{
    content: counter(colophon-idx, upper-roman) " ·";
    font-family: 'Cormorant Garamond Variable', 'Cormorant Garamond', var(--meryu-font-serif);
    font-style: italic;
    font-weight: 600;
    font-size: 15px;
    color: var(--meryu-gold-pin);
    letter-spacing: 0.04em;
}}

.colophon-cell p,
.colophon-cell span {{
    font-size: 15.8px;
    line-height: 1.56;
    color: var(--meryu-ink-soft);
    margin: 0;
}}

.colophon-links {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: center;
    gap: 14px 22px;
    margin-top: 2px;
}}

.colophon-imprint {{
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: 15.5px;
    letter-spacing: 0.07em;
    color: var(--meryu-ink-faint);
    margin: 4px 0 0;
}}

/* (G) Markdown 原生编译页与 M10 Backup 问答附录页 */
.reveal .slides section[data-markdown] > p,
.reveal .slides section[data-markdown] > ul,
.reveal .slides section[data-markdown] > ol {{
    max-width: 66ch;
}}

/* 书卷眉角卷标：纯粹斜体衬线与细底丝（零小方盒边框） */
.backup-badge {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 2px 4px 4px;
    font-family: var(--meryu-font-serif);
    font-style: italic;
    font-size: 15px;
    font-weight: 600;
    letter-spacing: 0.10em;
    color: var(--meryu-gold-pin);
    background: linear-gradient(90deg, transparent, color-mix(in srgb, var(--meryu-gold-pin) 54%, transparent), transparent) center bottom / 100% 1px no-repeat;
    border: 0;
    box-shadow: none;
    vertical-align: middle;
}}

.backup-badge::before {{
    content: "";
    width: 11px;
    height: 11px;
    flex-shrink: 0;
    background: var(--meryu-pip-gold-svg) no-repeat center / contain;
}}

/* 附录页独立 .backup-badge 自动钉在标题右侧 80px 版心上沿，严守 h2 全篇统一垂直基线高度 */
.reveal .slides section[data-backup] > .backup-badge {{
    position: absolute;
    top: 64px;
    right: var(--meryu-pad-x);
    margin: 0;
    z-index: 4;
}}

.reveal .slides section[data-backup] > h2:first-of-type {{
    padding-right: 144px;
}}

.reveal .slides section[data-backup] h2 .backup-badge {{
    margin-left: 14px;
    vertical-align: 0.12em;
}}

/* 左上博物志角花：与 M01 外框 (32px, 26px) 达到 0.3px 级精确套印 */
.meryu-folio-corner {{
    position: absolute;
    left: 20px;
    top: 15px;
    width: 156px;
    height: 156px;
    pointer-events: none;
    z-index: 4;
}}

.meryu-folio-corner svg,
.meryu-folio-rule svg,
.meryu-folio-plate svg,
.meryu-section-ornament svg {{
    display: block;
    width: 100%;
    height: 100%;
}}

.meryu-folio-rule {{
    width: min(100%, 420px);
    height: 42px;
    margin: 10px 0 16px;
    flex-shrink: 0;
}}

.meryu-folio-rule.center {{
    margin-left: auto;
    margin-right: auto;
}}

.meryu-folio-plate {{
    width: 100%;
    max-height: 368px;
    aspect-ratio: 760 / 448;
    display: flex;
    align-items: center;
    justify-content: center;
    box-sizing: border-box;
}}

/* 新归档彩釉夜景画版原色保护：Glacier 白昼模式下垫安静的古典深靛天鹅绒裱纸（零 45 度机甲切角） */
:root[data-mode="light"] .meryu-folio-plate.is-glazed-plate {{
    padding: 14px 16px;
    background: radial-gradient(120% 100% at 50% 34%, #162748 0%, #0A1326 100%);
    border: 1px solid rgba(28, 57, 107, 0.28);
    border-radius: 2px;
    clip-path: none;
    box-shadow: inset 0 0 0 3px #0C162B, inset 0 0 0 3.8px rgba(212, 169, 98, 0.30), 0 12px 26px -18px rgba(13, 27, 54, 0.38);
}}

.meryu-folio-plate.is-glazed-fullbleed {{
    padding: 0 !important;
    overflow: hidden;
    border-radius: 2px;
    clip-path: none;
    border: 1px solid color-mix(in srgb, var(--meryu-silver-soft) 28%, transparent);
}}

/* M29 星等真值矩阵：图例与单元格共用同一个可访问名称。 */
.reveal table.star-matrix {{
    border-bottom: 0;
}}
.reveal table.star-matrix tbody tr:last-child :is(th, td) {{
    border-bottom: 1.4px solid color-mix(in srgb, var(--meryu-silver) 64%, transparent);
}}
.reveal table.star-matrix :is(th, td):not(:first-child) {{
    text-align: center;
    width: 17%;
}}
.reveal table.star-matrix tbody th {{
    text-align: left;
    font-weight: 500;
}}
.star-matrix col.is-ours {{
    background: color-mix(in srgb, var(--meryu-optic-ink) 6%, transparent);
}}
.star-matrix caption {{
    caption-side: bottom;
    text-align: right;
    padding-top: 12px;
    font: 16px/1.5 var(--meryu-font-serif);
    color: var(--meryu-ink-soft);
}}
.star-state {{
    display: inline-block;
    width: 26px;
    height: 26px;
    vertical-align: middle;
}}
.star-state[aria-label="支持"] {{
    background: var(--meryu-gold-pin);
    mask: {_svg_uri('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 26 26"><path d="M13 0Q14 12 25 13Q14 14 13 26Q12 14 1 13Q12 12 13 0Z"/><circle cx="13" cy="13" r="4.5"/><path fill="none" stroke="black" d="M4 12A9 9 0 0 1 11 4M22 14A9 9 0 0 1 15 22"/></svg>')} center / contain no-repeat;
}}
.star-state[aria-label="部分支持"], .star-state[aria-label="不支持"] {{
    width: 17px;
    height: 17px;
    margin-inline: 4.5px;
    border-radius: 50%;
    box-sizing: border-box;
    border: 1.6px solid var(--meryu-optic-ink);
    background: linear-gradient(113.5deg, var(--meryu-optic-ink) 50%, transparent 50%);
}}
.star-state[aria-label="不支持"] {{
    background: none;
    border: 1.6px dashed var(--meryu-ink-faint);
}}
caption .star-state[aria-label] {{ margin-inline: 24px 6px; }}

/* M30 两幅原稿均保留完整边界，只在书缝内折光。 */
.split-plate {{
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    position: relative;
    gap: 84px;
    background: radial-gradient(ellipse 34% 80% at 76% 42%, color-mix(in srgb, var(--meryu-optic) 8%, transparent), transparent);
}}
.split-plate::before, .split-plate::after {{
    content: '';
    position: absolute;
    pointer-events: none;
    left: 50%;
    top: 50%;
    transform: translate(-50%, -50%);
}}
.split-plate::before {{
    width: 2px;
    height: 100%;
    background: linear-gradient(transparent, var(--meryu-silver) 35%, var(--meryu-gold-pin) 50%, var(--meryu-optic) 61%, transparent);
}}
.split-plate::after {{
    width: 64px;
    height: 138px;
    background: linear-gradient(155deg, var(--meryu-optic-ink), var(--meryu-gold-pin) 46%, var(--meryu-silver));
    mask: {_svg_uri('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 138"><g transform="rotate(23.5 32 69)"><path d="M32 2Q26 34 31 69Q37 106 32 136Q33 103 29 69Q24 34 32 2M32 69Q34 52 45 44Q42 57 32 69M29 78Q20 87 20 104Q27 96 29 78"/><path d="M32 54Q33 68 51 69Q33 70 32 84Q31 70 13 69Q31 68 32 54"/></g></svg>')} center / contain no-repeat;
}}
.reveal .split-plate > figure {{ margin: 0; min-width: 0; }}
.split-plate > figure:first-child {{ filter: saturate(.52); }}
.split-plate > figure > :is(img, svg) {{ display: block; width: 100%; height: auto; }}
.split-plate figcaption {{
    margin-bottom: 22px;
    color: var(--meryu-ink-soft);
    font: 600 22px/1.5 var(--meryu-font-serif);
}}
.split-plate figcaption em {{ margin-right: 16px; color: var(--meryu-ink-faint); }}
.split-plate > figure:last-child figcaption em {{ color: var(--meryu-gold-pin); }}

/* M31 由正文页的弹性布局将出处推向页脚，不覆盖正文与页码。 */
.citation-ribbon {{
    margin-top: auto;
    display: flex;
    flex-wrap: wrap;
    flex-shrink: 0;
    gap: 4px 26px;
    padding-top: 20px;
    background: var(--meryu-skim-svg) left top / 320px 12px no-repeat;
    font: 500 17px/1.45 var(--meryu-font-serif);
}}
.reveal .citation-ribbon cite {{
    padding-left: 18px;
    background: var(--meryu-pip-gold-svg) left .38em / 12px 12px no-repeat;
    color: var(--meryu-ink-soft);
    font-style: normal;
    overflow-wrap: anywhere;
}}
.citation-ribbon em {{ font-style: italic; color: var(--meryu-gold-pin); }}

/* ---------- 5. 分栏与明暗辅助类 ---------- */
.cols-2,
.cols-major,
.cols-minor,
.cols-3 {{
    display: grid;
    gap: 36px;
    width: 100%;
    align-items: start;
}}

.cols-2 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
.cols-major {{ grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr); }}
.cols-minor {{ grid-template-columns: minmax(0, 1fr) minmax(0, 1.32fr); }}
.cols-3 {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
.align-center {{ align-items: center; }}
.stack-v {{ display: flex; flex-direction: column; gap: 20px; }}

.dim {{ opacity: 0.83; transition: opacity 200ms var(--meryu-ease-out); }}
.accent {{ color: var(--meryu-optic-ink) !important; font-weight: 600; }}
.accent .katex {{ color: var(--meryu-optic-ink) !important; }}
.accent-gold {{ color: var(--meryu-gold-pin) !important; font-weight: 600; }}
.accent-gold .katex {{ color: var(--meryu-gold-pin) !important; }}
.accent-seal {{ color: var(--meryu-seal) !important; font-weight: 600; }}

.reveal .progress {{ height: 2px; background: transparent; color: var(--meryu-gold-pin); }}
.reveal .controls {{ color: var(--meryu-gold-pin); bottom: 16px; right: 16px; }}

.reveal .slides section .fragment:not(code.hljs) {{
    opacity: 0;
    transition: opacity 260ms var(--meryu-ease-out);
}}
.reveal .slides section .fragment.visible:not(code.hljs) {{
    opacity: 1;
}}

@media screen {{
    .reveal .slides section code.hljs.fragment {{ transition: none; }}
    html:not(.print-pdf) .reveal pre > code:has(~ code.hljs.fragment.visible) {{
        visibility: hidden !important;
    }}
}}

/* 步骤标题先行，讲到当前步才展开说明；预留笔触高度，切换不重排。 */
.reveal .slides section :is(.orbit-step, .chronicle-item).fragment {{
    visibility: visible;
    opacity: 1;
}}
.fragment:not(.visible).orbit-step > span:last-child,
.fragment:not(.visible).chronicle-item .chronicle-desc {{ visibility: hidden; }}
.fragment.visible:not(.current-fragment).orbit-step strong,
.fragment.visible:not(.current-fragment).chronicle-item .chronicle-title {{ color: var(--meryu-ink-soft); }}

@media screen and (prefers-reduced-motion: no-preference) {{
    html:not(.print-pdf) .orbit-step.current-fragment,
    html:not(.print-pdf) .chronicle-item.current-fragment .chronicle-content {{
        animation: meryu-pluck 420ms var(--meryu-ease-out);
    }}
    html:not(.print-pdf) .current-fragment :is(.orbit-node, .chronicle-pin)::after {{
        animation: meryu-glint 460ms var(--meryu-ease-out);
    }}
    html:not(.print-pdf) .vernier-row.fragment:not(.visible) .vernier-fill {{ width: 0; }}
    html:not(.print-pdf) .vernier-row.fragment .vernier-fill {{ transition-duration: 520ms; }}
    html:not(.print-pdf) .vernier-row.fragment.visible .vernier-fill::after {{
        animation: meryu-glint 320ms 330ms var(--meryu-ease-out);
    }}
    html:not(.print-pdf) .meryu-diagram .fragment.visible :is(.diag-edge, .diag-edge-active),
    html:not(.print-pdf) .meryu-diagram .fragment.visible:is(.diag-edge, .diag-edge-active) {{
        stroke-dasharray: 102;
        animation: meryu-trace 600ms var(--meryu-ease-out);
    }}
}}
@keyframes meryu-pluck {{
    from {{ background-size: 0 2px; }}
    46% {{ background-size: 128px 16px; }}
}}
@keyframes meryu-glint {{
    0% {{ filter: none; }}
    32% {{ filter: drop-shadow(0 0 4px var(--meryu-optic-ink)); }}
    100% {{ filter: none; }}
}}
@keyframes meryu-trace {{
    from {{ stroke-dashoffset: 102; stroke: var(--meryu-gold-pin); }}
    to {{ stroke-dashoffset: 0; }}
}}

@media (prefers-reduced-motion: reduce) {{
    .reveal-viewport,
    .reveal a,
    .reveal a.backup-ref,
    .reveal .slides section .fragment,
    .reveal pre code.has-highlights tr,
    .vernier-fill,
    .toc-item {{
        transition: none !important;
        transform: none !important;
    }}
}}

/* 学术放映：将尺规读数优先于装帧；留出讲演的呼吸。 */
.reveal .slides section:not([data-variant]) {{--meryu-pad-top:83px;}}
.reveal .slides section:not([data-variant])>h2:first-of-type {{margin-bottom:38px;line-height:1.28;text-wrap:balance;font-variant-numeric:lining-nums;color:color-mix(in srgb,var(--meryu-ink) 85%,var(--meryu-etch));}}
.reveal .slides :is(p,li,.orbit-step span) {{text-wrap:pretty}}
.reveal .slides .orbit-step span {{text-wrap:balance}}
.reveal .slides .orbit-step strong{{font-size:24px}}
.reveal .slides .orbit-node{{font-size:19px;color:var(--meryu-line);border-color:var(--meryu-etch)}}
.reveal .slides .dial-value{{font-variant-numeric:lining-nums tabular-nums;font-size:64px}}
.reveal .slides .dial-unit{{color:var(--meryu-ink-soft);font-size:21px;margin-left:9px}}
.reveal .slides .dial-delta{{font:17px/1.5 var(--meryu-font-sans);margin-top:7px}}
.reveal .slides .dial-stat{{padding-bottom:23px;background-size:252px 34px}}
.reveal .slides .vernier-row{{padding-block:11px}}
.reveal .slides .vernier-bars{{gap:14px}}
.reveal .slides table:not(.hljs-ln) thead th{{font:600 19px/1.44 var(--meryu-font-sans);letter-spacing:0;padding:14px 10px;background:color-mix(in srgb,var(--meryu-line) 6%,transparent)}}
.reveal .slides table:not(.hljs-ln) tbody td{{padding:14px 10px}}
.reveal .slides table:not(.hljs-ln) tbody tr.is-current td:first-child{{padding-left:26px}}
.reveal .slides table:not(.hljs-ln) tr.is-current{{background:linear-gradient(90deg,color-mix(in srgb,var(--meryu-optic) 11%,transparent),color-mix(in srgb,var(--meryu-gold-pin) 6%,transparent));border-block:1px solid var(--meryu-silver-soft)}}
.reveal .slides .diagram-frame{{align-self:center}}
.meryu-diagram .diag-label{{font-size:13.6px}}
.meryu-diagram text:not([class]){{font-size:17.5px}}
.reveal pre code.has-highlights tr.highlight-line {{background:linear-gradient(90deg,color-mix(in srgb,var(--meryu-gold-pin) 21%,transparent), color-mix(in srgb,var(--meryu-optic) 13%,transparent) 76%, transparent); box-shadow:inset 3px 0 var(--meryu-gold-pin)}}
.reveal .slides .math-gloss{{font-size:17px}}
.reveal .slides .meryu-footer{{font-size:15px}}
.reveal .controls {{font-size:7px;bottom:2px;right:4px}}
@media (hover:hover) {{html body .meryu-lab-pill:not(:hover):not(:focus-within){{opacity:0}}}}
.reveal .slides .hljs.has-highlights tr:not(.highlight-line) {{opacity:.85}}
.reveal .slides pre code.has-highlights tr.highlight-line {{box-shadow:none}}
.reveal .slides pre code.has-highlights tr.highlight-line td.hljs-ln-numbers {{box-shadow:inset 2px 0 var(--meryu-gold-pin)}}
.reveal .slides pre code table.hljs-ln td.hljs-ln-numbers {{color:var(--meryu-ink-faint)}}
.reveal .slides blockquote:not(:has(cite))::after {{position:static;display:block;margin-left:auto;width:64%;height:22px;opacity:.64}}
.reveal .slides blockquote:not(:has(cite)) p:last-child {{margin:0}}
.reveal .slides .toc-item.is-dim {{opacity:.84}}
.reveal .slides .quadrant :is(.quadrant-tag,.quadrant-zone,.quadrant-axis-x,.quadrant-axis-y) {{font-size:16px}}
.reveal .slides .plate-subcap {{font-size:18px}}
.reveal .slides .tag {{font-size:17px;font-style:normal}}
.reveal .slides section>.cols-2:has(.diagram-frame) {{margin-block:auto}}
.reveal .slides .meryu-diagram .diag-node .diag-label{{font-size:12.5px}}
.reveal .slides .meryu-diagram .diag-node.is-ours>rect:first-of-type {{fill:color-mix(in srgb,var(--meryu-optic) 5%,transparent)}}
.reveal .slides .diagram-legend {{font-size:16px}}
.reveal .slides .dial-value {{color:color-mix(in srgb,var(--meryu-line) var(--dial-mix,74%),var(--meryu-ink));}}
.reveal .slides section[data-backup] {{--meryu-pad-top:58px;--meryu-text-sm:16.5px}}
.reveal .slides section[data-backup] table:not(.hljs-ln) tbody td {{padding-block:10px}}
.reveal .slides section[data-backup]>h2:first-of-type {{margin-bottom:20px}}
.reveal .slides section[data-variant="folio"]:not([hidden]):not(.stack) {{justify-content:safe center;padding:106px 104px 86px}}
.reveal .slides .focus-quote {{font-size:38px;line-height:1.45;max-width:24em;text-wrap:pretty;color:var(--meryu-ink);margin:0}}
.reveal .slides .focus-sub {{font-size:20px;max-width:42em;margin:0}}
.reveal .slides .focus-wrap {{gap:19px}}
.reveal .slides .plate-sub :is(svg,img){{max-height:350px}}
.reveal .slides figure.plate-mount.is-dual {{margin-block:auto}}
.reveal .slides .plate-callout {{font-size:18px}}
.reveal .slides section:not([data-backup]) .vernier-label {{text-wrap:balance}}
.reveal .slides section[data-variant="section"] .meryu-section-right h2 {{text-wrap:balance}}

{(SLIDES_DIR / 'instruments.css').read_text(encoding='utf-8')}
{(SLIDES_DIR / 'plume.css').read_text(encoding='utf-8')}
{(SLIDES_DIR / 'binding.css').read_text(encoding='utf-8')}
{(SLIDES_DIR / "voyage.css").read_text(encoding="utf-8")}

/* ---------- Lab 右上角分段预览条（避让页脚左栏与右下角翻页键） ---------- */
.meryu-lab-pill {{
    position: fixed;
    top: 12px;
    right: 16px;
    z-index: 40;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 4px 10px;
    background: var(--meryu-card);
    border: 1px solid var(--meryu-plaque-outer);
    border-radius: 999px;
    box-shadow: var(--meryu-plaque-shadow);
    font-family: var(--meryu-font-serif);
    font-size: 13.5px;
    color: var(--meryu-ink-soft);
    opacity: 0.62;
    transition: opacity 160ms var(--meryu-ease-out);
}}

.meryu-lab-pill:hover,
.meryu-lab-pill:focus-within {{ opacity: 1; }}

.meryu-seg {{
    display: inline-flex;
    background: var(--meryu-well);
    border-radius: 999px;
    padding: 2px;
}}

.meryu-seg label {{
    padding: 2px 10px;
    border-radius: 999px;
    cursor: pointer;
    color: var(--meryu-ink-faint);
    user-select: none;
}}

.meryu-seg input {{ position: absolute; opacity: 0; pointer-events: none; }}

.meryu-seg label:has(input:checked) {{
    background: var(--meryu-card);
    color: var(--meryu-gold-pin);
    font-weight: 600;
}}

.meryu-lab-pill select,
.meryu-lab-pill a {{
    font: inherit;
    color: var(--meryu-ink-soft);
    background: transparent;
    border: 0;
    padding: 2px 6px;
    cursor: pointer;
    text-decoration: none;
}}

.meryu-lab-pill select {{
    background: var(--meryu-well);
    border-radius: 999px;
    padding: 2px 8px;
}}

:fullscreen .meryu-lab-pill,
:-webkit-full-screen .meryu-lab-pill,
html.print-pdf .meryu-lab-pill {{ display: none !important; }}

@media print {{
    @page {{ margin: 0; }}
    *, *::before, *::after {{ -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
    .meryu-lab-pill {{ display: none !important; }}
    .reveal .controls, .reveal .progress, .reveal .slide-number {{ display: none !important; }}
    .reveal-viewport {{ background: var(--meryu-paper) !important; }}
    .reveal .slides section {{ box-shadow: none !important; border-radius: 0 !important; }}
    .reveal .slides section .fragment:not(code), .fragment .chronicle-desc, .orbit-step.fragment > span {{ visibility: visible !important; opacity: 1 !important; transform: none !important; }}
    .reveal .slides section pre > code.hljs.fragment:not(:first-child) {{ display: none !important; }}
}}

html.print-pdf *, html.print-pdf *::before, html.print-pdf *::after {{ animation: none !important; transition: none !important; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
html.print-pdf .reveal .slides .pdf-page {{ background: var(--meryu-paper) !important; }}
html.print-pdf .reveal .slides .pdf-page > section {{ box-shadow: none !important; border-radius: 0 !important; }}
html.print-pdf .reveal .slides section .fragment:not(code), html.print-pdf .fragment .chronicle-desc, html.print-pdf .orbit-step.fragment > span {{ visibility: visible !important; opacity: 1 !important; transform: none !important; }}
html.print-pdf .reveal .slides section pre > code.hljs.fragment:not(:first-child) {{ display: none !important; }}
"""


def main() -> None:
    if str(SLIDES_DIR) not in sys.path:
        sys.path.insert(0, str(SLIDES_DIR))
    import craft_voyage
    import build_genesis

    craft_voyage.main()
    build_genesis.build(SLIDES_DIR)

    dark = _mode_tokens("dark")
    light = _mode_tokens("light")

    variants = {k: _mode_tokens('light', k) for k in ('glacier','prism')}
    failures = [msg for spec in (dark, light, *variants.values()) for msg in audit_mode(spec)]
    if failures:
        for msg in failures:
            print("FAIL", msg, file=sys.stderr)
        raise SystemExit(1)

    out_css = SLIDES_DIR / "meryu.css"
    out_css.write_text(build_css(dark, light, variants), encoding="utf-8")
    print(f"==> 已生成 {out_css.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
