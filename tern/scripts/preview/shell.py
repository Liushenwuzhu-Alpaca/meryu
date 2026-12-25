"""悬弦标签、回弦文件树和星图命令面板。"""

from pathlib import Path

from . import chart, image


_ART = Path(__file__).with_name("shell")


def render(mode: str, colors: dict) -> str:
    dark = mode == "dark"
    tones = {
        **colors,
        "bow": colors["line" if dark else "prismA"],
        "rim": colors["lineCool" if dark else "lineSoft"],
        "field": colors["raise" if dark else "card"],
        "water": colors["opticSoft" if dark else "beam"],
        "star": "#fff3cd" if dark else colors["line"],
        "shine": ".22" if dark else ".12",
        "engraving": colors["ink" if dark else "lineSoft"],
        "shade": colors["lineCool" if dark else "lavender"],
        "thread": colors["line" if dark else "lineSoft"],
        "tip": colors["artInk" if dark else "line"],
        "fade": colors["lineCool" if dark else "beam"],
        "glint": colors["opticPale" if dark else "prismA"],
    }

    def art(name: str) -> str:
        svg = (_ART / f"{name}.svg").read_text(encoding="utf-8")
        return image(svg.format_map(tones))

    desktop = "html.tabs-h.lay-tiles:not(.tn-phone)"
    bar = f"{desktop} #tabbar"
    tabs = f"{bar} .tb-tabs"
    layouts = "html:is(.tabs-h, .tabs-v).lay-tiles"
    tree = f"{layouts}:not(.tn-phone) .ft.on"
    fixed = f"{layouts}:not(.tn-phone, .ft-over) .ft.on"
    body = f"{tree}:not(.t-changes, .t-refs, .offline) .ft-body"
    # 诸天加冕的昼夜原画有不同的雾层。虚拟列表保留宿主计算的全高，卷末图不参与压缩。
    crown = art(f"crown-{mode}")
    return f"""
{bar} .tb-sp {{ background: none; }}
@media (prefers-contrast: no-preference) {{
    {bar} {{
        background-image: {art('start')}, {art('end')}, linear-gradient(90deg, transparent, rgb(from {tones['bow']} r g b/24%) 8%, rgb(from {tones['bow']} r g b/17%) 62%, transparent);
        background-size: 72px 7px, 224px 7px, 100% 1px;
        background-repeat: no-repeat;
        background-position: left bottom, right bottom, bottom;
    }}
    {tabs}:not(.flying) .tt.on:not(.leaving, .lifted, .picked, .drop, [data-tc]) {{ background: transparent; overflow: visible; }}
    {tabs}:not(.flying) .tt.on:not(.leaving, .lifted, .picked, .drop, [data-tc]):not(:focus-visible) {{ box-shadow: none; }}
    {tabs}:not(.flying) .tt.on:not(.leaving, .lifted, .picked, .drop, [data-tc]):not(.working) > .tx > .nm {{ color: var(--t1); }}
    {tabs}:not(.flying) .tt.on:not(.leaving, .lifted, .picked, .drop, [data-tc]).working > .tx > .nm {{ color: transparent; }}
    {tabs}:is(.dragging, .landing) .tt.lifted:not([data-tc]) {{ background: {colors['card']}; }}
    {tabs}.flying .tt.on:not(.leaving, .lifted, .picked, .drop, [data-tc]) ~ .tb-view .tb-glide .tb-pill {{ visibility: hidden; }}
    {tabs}.flying .tt.on:not(.leaving, .lifted, .picked, .drop, [data-tc]) ~ .tb-view .tb-glide::before,
    {tabs}:not(.flying) .tt.on:not(.leaving, .lifted, .picked, .drop, [data-tc])::before {{
        content: "";
        position: absolute;
        inset: -3px 0 -7px;
        z-index: -1;
        pointer-events: none;
        background-image: {art('active')};
        background-size: 100% 100%;
        background-repeat: no-repeat;
    }}
    {tabs} .tt:not(.on, .working, .leaving, .picked, .drop, [data-tc]):not(:hover, :focus-visible) {{ overflow: visible; }}
    {tabs} .tt:not(.on, .working, .leaving, .picked, .drop, [data-tc]):not(:hover, :focus-visible)::before {{
        content: "";
        position: absolute;
        pointer-events: none;
        inset: auto 0 -6px;
        height: 5px;
        background-image: {art('idle')};
        background-size: 100% 100%;
        background-repeat: no-repeat;
    }}
    {tabs} .tt:not(.working, .leaving, [data-tc]) > .fc > .tn-face[data-program="shell"]:only-child:not(.g, [data-icon], [data-st]) {{
        background-image: {art('terminal')};
        background-size: 100% 100%;
        background-position: center;
        background-repeat: no-repeat;
    }}
    {tabs} .tt:not(.working, .leaving, [data-tc]) > .fc > .tn-face[data-program="shell"]:only-child:not(.g, [data-icon], [data-st]) > svg.ico {{ opacity: 0; }}
    {tabs} .tt:not(.working, .leaving, [data-tc]) > .tn-tx {{
        background-image: {art('close')};
        background-size: calc(10px + var(--chord-grow, 0px)) calc(10px + var(--chord-grow, 0px));
        background-position: center;
        background-repeat: no-repeat;
    }}
    {tabs} .tt:not(.working, .leaving, [data-tc]) > .tn-tx > svg.ico {{ opacity: 0; }}
    {bar} .tb-add:not(.drop, :disabled) {{
        background-image: {art('add')};
        background-size: calc(15px + var(--chord-grow, 0px)) calc(15px + var(--chord-grow, 0px));
        background-position: center;
        background-repeat: no-repeat;
    }}
    {bar} .tb-add:not(.drop, :disabled) > svg.ico {{ opacity: 0; }}
    {tabs} .tt:not(.working, .leaving, [data-tc]):not(.on, :hover, :focus-visible) > .fc > .tn-face[data-program="shell"]:only-child:not(.g, [data-icon], [data-st]) {{ opacity: .75; }}
    {tabs}:not(.dragging, .landing) .tt:hover:not(.on, .working, .leaving, .picked, .drop, :focus-visible, [data-tc]) {{ overflow: visible; }}
    {tabs}:not(.dragging, .landing) .tt:hover:not(.on, .working, .leaving, .picked, .drop, :focus-visible, [data-tc])::before {{
        content: "";
        position: absolute;
        pointer-events: none;
        inset: 25px 4px -6px;
        background: {art('hover')} center / 100% 100% no-repeat;
        animation: chord-swell .16s cubic-bezier(.16,1,.3,1);
    }}
}}
@keyframes chord-swell {{
    from {{ transform: scaleX(.42); opacity: .36; }}
    to {{ transform: none; opacity: 1; }}
}}
@media (prefers-reduced-motion: reduce) {{
    {tabs}:not(.dragging, .landing) .tt:hover:not(.on, .working, .leaving, .picked, .drop, :focus-visible, [data-tc])::before {{ animation: none; }}
}}
@media (prefers-contrast: no-preference) {{
    {fixed} > .ft-head {{ --meryu-scale: none; }}
    {fixed} > .ft-grip::before {{
        content: "";
        position: absolute;
        pointer-events: none;
        left: -68.5px;
        top: -.5px;
        width: 96px;
        height: 305px;
        background: {art('joint')} center / contain no-repeat;
    }}
    {fixed} > .ft-head .ft-name:not(.none) {{
        font-family: "Noto Serif CJK SC", serif;
        font-weight: 550;
        letter-spacing: -0.12px;
    }}
    {fixed} > .ft-head:not(:has(.ft-title.open, .ft-name.none))::after {{
        content: "";
        position: absolute;
        pointer-events: none;
        left: 12px;
        right: 12px;
        bottom: 0;
        height: 7px;
        background: {art('heading')} left bottom / 136px 7px no-repeat;
    }}
    {tree} .tree-row.ft-row {{
        background-image: repeating-linear-gradient(90deg, rgb(from {tones['rim']} r g b/{23 if dark else 21}%) 0 1px, transparent 1px 14px);
    }}
    {tree} .ft-row.dir.open > .ft-ic::before {{
        content: "";
        pointer-events: none;
        position: absolute;
        left: -14px;
        top: 11px;
        width: 15px;
        height: 9px;
        background: {art('branch')} center / contain no-repeat;
    }}
    {tree} .ft-row.cur:not(.drop)::before {{
        background-image: {art('overlay')};
        background-position: left center;
        background-repeat: no-repeat;
    }}
    {tree}.focus .ft-row.cursor:not(.drop)::before {{
        box-shadow: inset 0 0 0 1px {colors['optic']};
    }}
    {body} {{ display: flex; flex-direction: column; }}
    {body} > .rows {{ flex: none; }}
    {body}::after {{
        content: "";
        display: block;
        pointer-events: none;
        flex: none;
        height: 200px;
        margin: auto 8px 0;
        background: {crown} center / contain no-repeat;
    }}
    {fixed} .ft-row.cur:not(.drop)::before {{ background-image: {art('current')}; }}
    {fixed} > .ft-grip::after {{
        content: ""; position: absolute; pointer-events: none;
        bottom: 0; right: 1px; width: 32px; height: 220px;
        background: {art('tail')} center / contain no-repeat;
    }}
}}
""" + chart.render(mode, colors, art("sky"), art("ripple"))
