"""开场画与笺台。"""

from pathlib import Path

from . import image


_ART = Path(__file__).with_name("desk")


def render(mode: str, colors: dict) -> str:
    dark = mode == "dark"
    line, optic, card = colors["line"], colors["optic"], colors["card"]
    highlight = colors["lineSoft"] if dark else colors["white"]
    edge = colors["rule" if dark else "sky"]
    shadow = colors["shadowTint"]
    focus = "#7199b6" if dark else "#6385a5"
    send_gradient = (
        f"{colors['dim']}, {colors['paper']} 56%, {edge}"
        if dark else f"{colors['lineSoft']}, {line} 56%, {colors['lineSoft']}"
    )

    def ornament(name: str) -> str:
        svg = (_ART / f"{name}.svg").read_text(encoding="utf-8")
        return image(svg.format(line=line, optic=optic, highlight=highlight))

    fresh = ".sf-main.sf-chat-reader.sf-fresh"
    pane = "html.tn-themed .tn-stage .tn-pane > .tn-body > .tv"
    opening = f"{pane}:has(.tv-block:not(.gone, .cramped) > {fresh}"
    editor = ".sf-dock.sf-chat-reader:not(.sf-folded, .sf-compact) .sf-col[data-role='omp.editor']"
    desk = f"{editor}:not(:has([data-role='omp.composer.mode']))"
    focused = f"{desk}:has(.sf-editor.focused)"
    choice = f"{desk} .sf-row:is([data-role='omp.composer.model'], [data-role='omp.composer.effort'])"
    send = f"{desk} [data-role='omp.composer.send']"

    return f"""
{editor} > .sf-row[data-role='omp.composer.line'] > .sf-expand.on {{
    margin-left: 4px;
}}

@media (prefers-contrast: no-preference) {{
    /* 直接替换画面，横竖标签均不再读取旧版穹顶变量。 */
    {opening})::before {{
        inset: 0;
        z-index: 0;
        background-image: {image((_ART / f'letter-{mode}.svg').read_text(encoding='utf-8'))};
        background-size: cover;
        background-position: center center;
    }}
    {opening}.sf-intro-dot-matrix)::before {{
        background-image: {image((_ART / f'moor-{mode}.svg').read_text(encoding='utf-8'))};
    }}
    {fresh} .sf-slot.open::before {{ background-image: none; }}

    {desk} {{
        border-radius: 24px 24px 32px 38px;
        background-color: var(--meryu-card);
        background-image: {ornament('lower-left')}, {ornament('lower-right')}, {ornament('upper-left')},
            linear-gradient(170deg, transparent 36%, rgb(from var(--meryu-optic) r g b/10%));
        background-size: 120px 80px, 120px 80px, 78px 28px, 100% 100%;
        background-position: left bottom, right bottom, left top, center;
        background-repeat: no-repeat;
        box-shadow: inset 0 0 0 1px rgb(from var(--meryu-optic) r g b/30%);
    }}
    .tn-pane.on {focused} {{
        box-shadow: inset 0 0 0 1px rgb(from var(--meryu-optic) r g b/62%), 0 4px 15px rgb(from var(--meryu-optic) r g b/9%);
    }}
    .tn-pane.on .tv:has({fresh}) {focused} {{
        box-shadow: inset 0 0 0 1px {focus}, inset 0 -2px 0 {focus}26;
    }}
    {choice} {{
        margin-left: 6px;
        border-radius: 14px 8px 14px 8px;
        background: linear-gradient(165deg, {edge}, {card} 42%, {colors['well']});
        box-shadow: inset 0 1px 0 {colors['lineSoft']}99, inset 0 -1px 0 {optic}70,
            inset 0 0 0 1px {optic}42, 0 2px 3px {shadow}26;
    }}
    {choice} > .sf-icon:first-child {{ color: {line}; }}
    {choice}:hover {{ background: linear-gradient(155deg, {edge}, {card}); }}
    {desk} .sf-expand.on {{
        opacity: .83;
        color: {colors['inkSoft']};
        background: {card};
        box-shadow: inset 0 0 0 1px {optic}55, inset 0 1px 0 {line}66;
    }}
    {desk} .sf-expand.on:hover {{ opacity: 1; color: {line}; }}
    {send} .kbd {{
        border-radius: 50%;
        font-size: 16px;
        background: {ornament('send')} center / 100% 100% no-repeat, linear-gradient(150deg, {send_gradient});
        color: {highlight};
        box-shadow: inset 0 0 0 1px {line}, 0 0 0 2px {card}, 0 -1px 0 3px {line}b0, 0 1px 0 3px {optic}88;
    }}
    {send}:hover .kbd {{
        box-shadow: inset 0 0 0 1px {line}, 0 0 0 2px {card}, 0 0 0 3px {line}, 0 0 9px {optic}66;
    }}
}}
"""
