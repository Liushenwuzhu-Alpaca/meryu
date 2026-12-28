"""Desktop Reader: pending questions, task progress, Agent Hub and review cues."""

from . import image

ROOT = "html.tn-themed:not(.tn-phone)"


def drawing(width: int, height: int, art: str) -> str:
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" fill="none" stroke-linecap="round" stroke-linejoin="round">{art}</svg>'
    return image(svg)


def pending(dark: bool) -> str:
    gold, silk, paper = ("#ffda93", "#94dce6", "#1a2234") if dark else ("#88490a", "#226976", "#fffcf4")
    card = f'{ROOT} .tn-pane.multi:not(.on) .sf-chat-reader [data-role="omp.ask.card"]'
    lantern = drawing(
        94,
        24,
        f'''
    <path stroke="{silk}" opacity=".78" stroke-width=".8" d="M2 18Q13 18 19 20T38 19T61 18M35 22H50M55 20H71M67 16H91"/>
    <path stroke="{gold}" stroke-width=".9" d="M2 2Q20 9 30 3V6M30 3Q44 8 67 1M25 9L30 6L35 9L33 15L27 15Z M30 15V18M48 6V10"/>
    <path fill="{gold}" d="M27 10H33L32 14H28ZM48 8Q48 12 51 12Q48 12 48 16Q48 12 45 12Q48 12 48 8M26 19L33 19L29 21Z"/>''',
    )
    return f"""
@media (prefers-contrast:no-preference) {{
{card} {{background-color:{paper};background-image:radial-gradient(ellipse 320px 132px at 78px 0px,{gold}32,transparent);border-color:{gold}75;}}
{card} .sf-editor.focused .sf-caret {{clip-path:inset(75% 0 0 0);}}
@container pane (width > 360px) {{
{card} [data-role="omp.ask.card.tag"] {{position:relative;}}
{card} [data-role="omp.ask.card.tag"]::after {{content:"";position:absolute;top:-3px;left:calc(100% + 8px);width:94px;height:24px;background:{lantern} no-repeat;pointer-events:none;}}
}}
}}
"""


def picture(w: int, h: int, paths: str, stretch: bool = False) -> str:
    ratio = "none" if stretch else "xMidYMid meet"
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" preserveAspectRatio="{ratio}" fill="none" stroke-width=".8" stroke-linecap="round">{paths}</svg>'
    return image(svg)


def tray(dark: bool) -> str:
    mist, sea, gold, leaf, wash = (
        ("#b0bed7", "#83e2ef", "#ffda90", "#91debb", "#183247")
        if dark
        else ("#52627b", "#006779", "#95520b", "#116745", "#dff1f3")
    )
    card = f"{ROOT} .sf-chat-reader .sf-tray:not(.tier-row) .sf-tray-card:not([data-waiting],.viewed,.grouped)"
    sail = picture(
        68,
        11,
        f'''<path stroke="{gold}" d="M1 9Q12 9 24 8M33 1V7M41 9H51M47 7H66"/><path fill="{gold}" d="M32 0Q30 4 31 6H24Q28 4 32 0M35 1L40 6H35Z M22 7Q31 8 43 6L38 9.5H26Z M53 1Q53 4 57 4Q53 4 53 7Q53 4 49 4Q53 4 53 1Z"/>''',
    )
    waves = {
        "queued": (mist, '<path stroke-dasharray="1 4" d="M8 7H83M124 7H219"/>'),
        "running": (
            sea,
            '<path d="M0 7Q28 8 48 5T92 5Q120 10 165 6T234 7M15 9Q36 9 54 6M118 9Q148 9 173 7"/>',
        ),
        "done": (leaf, '<path d="M0 7H58M73 7H234M29 5H80M48 9H68"/>'),
    }
    rules = []
    for state, (ink, art) in waves.items():
        p = f'{card}[data-status="{state}"]'
        horizon = picture(234, 11, f'<g stroke="{ink}" opacity=".43">{art}</g>', True)
        rules.append(f"""{p} {{background-image:{horizon};background-size:100% 11px;background-repeat:no-repeat;}}
{p} [data-role="omp.tray.name"] {{color:{ink};}}
{p}[aria-selected="true"] {{--t3:{mist};--t4:{mist};background-color:{wash};background-image:{sail},{horizon},linear-gradient(115deg,{ink}12,transparent 78%);background-size:68px 11px,100% 11px,100% 100%;background-position:44% top,left top,left top;border-radius:6px;}}""")
    return "@media (prefers-contrast:no-preference) {\n" + "\n".join(rules) + "\n}\n"


def reports(dark: bool) -> str:
    cyan, mint, gold = ("#8ddfeb", "#9bdfc3", "#ffda8b") if dark else ("#006779", "#14664d", "#874b0a")
    agent = f"{ROOT} .sf-chat-reader .sf-tool .sf-agent"
    pennant = drawing(
        14,
        60,
        f'''
    <path stroke="{mint}" stroke-width=".8" d="M7 1Q13 17 7 27T7 59M7 18L11 25 7 32 3 25Z"/>
    <path fill="{gold}" d="M7 18Q7 25 13 25Q7 25 7 32Q7 25 1 25Q7 25 7 18M7 3L14 6 7 9Z"/>''',
    )
    return f"""
@media (prefers-contrast:no-preference) {{
{agent}.st-running .sf-agent-name {{color:{cyan};}}
{agent}.st-done .sf-agent-name {{color:{mint};}}
{agent}.st-done.collapsible:not(.collapsed) .sf-agent-name {{color:{gold};}}
{agent}.st-done > .sf-agent-kids {{position:relative;border-color:{mint}58;background:linear-gradient(105deg,{mint}0e,transparent 65%);}}
{agent}.st-done > .sf-agent-kids::before {{content:"";position:absolute;left:-7.5px;top:0;width:14px;height:min(100%,60px);background:{pennant} no-repeat;pointer-events:none;}}
}}
"""


def agents(dark: bool) -> str:
    ink, sea, gold, paper, wash = (
        ("#d3e4f6", "#80dce7", "#ffda8b", "#101f33", "#234157")
        if dark
        else ("#284057", "#126974", "#98500a", "#f4faff", "#d5edf1")
    )

    def coast_image(width: int, height: int, art: str) -> str:
        src = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" fill="none" stroke="{sea}" stroke-width=".8" stroke-linecap="round" stroke-linejoin="round">{art}</svg>'
        return image(src)

    coast = coast_image(
        262,
        50,
        f'''
    <defs><linearGradient id="light"><stop stop-color="{gold}" stop-opacity="0"/><stop offset="1" stop-color="{gold}" stop-opacity=".32"/></linearGradient></defs>
    <path fill="url(#light)" stroke="none" d="M201 14L12 43 46 23Z"/>
    <path d="M2 41Q38 40 84 42T170 40M95 45Q140 43 174 44M149 41L166 38 174 34 180 35 189 29 207 30 216 35 226 33 241 40 260 42M176 39l14-8 -5 7 12-4 11 5 6-2 21 5M188 45h32"/>
    <path stroke="{ink}" fill="{paper}" d="M193 31L196 17H204L207 31M194 17H206M196 16V11H204V16M194 11L200 6 206 11ZM200 6V3"/>
    <path stroke="{gold}" d="M196 24L204 21M197 28L205 25M200 10V17M195 14H205M89 35L191 15"/>
    <path fill="{gold}" stroke="none" d="M200 8Q200 13 209 14Q200 14 200 20Q199 14 191 14Q199 13 200 8M69 22L69 36H58ZM71 28L77 36H71ZM54 37H81L75 40H61Z"/>
    <path d="M45 39H57M72 44h-9M81 38H96M222 22q4-2 6 0q2-4 7-5"/>''',
    )
    star = coast_image(
        110,
        9,
        f'<path d="M0 7Q40 7 74 4T109 5"/><path fill="{gold}" stroke="none" d="M76 0Q76 4 83 4Q76 5 76 9Q75 5 69 4Q75 4 76 0"/>',
    )
    p = f'{ROOT} .sf-picker.lay-rows.pv-side .pk-sheet[aria-label="Agents"]'
    return f"""\n@media (prefers-contrast:no-preference) {{
{p} .pk-head {{background-image:{coast};background-position:94% center;background-size:min(34%,262px) 50px;background-repeat:no-repeat;}}
{p} .pk-selbar {{background:linear-gradient(100deg,{wash},{sea}14);box-shadow:inset 2px 0 {sea};}}
{p} .pk-row.sel:not(.off) {{background-image:{star};background-position:24px bottom;background-size:110px 9px;background-repeat:no-repeat;}}
{p} .pk-row.sel:not(.off) .pk-label, {p} .pk-pv .sf-row.al-center > .sf-text.nowrap {{color:{gold};}}
{p} .pk-row.sel:not(.off) :is(.pk-fact,.pk-chip,.pk-detail,.pk-detail .t) {{color:{ink};}}
{p} .pk-pv {{background-image:{star},linear-gradient(155deg,{sea}0e,transparent 45%);background-position:20px 8px,left top;background-size:110px 9px,100% 100%;background-repeat:no-repeat;}}
{p} .pk-pv .sf-section-head {{color:{sea};}}
}}\n"""


def logbook(dark: bool) -> str:
    sea, gold, ink = ("#8adddf", "#ffda8b", "#d3e4f6") if dark else ("#126974", "#88490a", "#284057")
    picker = f"{ROOT} .sf-picker.lay-rows"
    hub = '.pk-sheet[aria-label="Agents"]'
    log = f"{picker}.pv-none {hub}"
    # From the same tower, the boat is now seen end-on; its wake keeps time.
    wake = drawing(
        262,
        50,
        f'''
    <g stroke="{sea}" stroke-width=".8">
    <path d="M3 42Q48 41 101 30T199 27Q164 17 146 25T119 35T76 42M119 43Q138 42 174 31M188 36L206 32Q226 39 260 39M198 42H230"/>
    <path d="M94 29v7M109 25v8M124 23v6M138 18v9M154 17v6M170 17v6M186 17v7"/>
    <path d="M191 31L202 27 216 34M199 38H213M211 15q5-2 7 0q3-6 11-6M235 18q3-2 5 0l6-5"/>
    </g>
    <path fill="{gold}" d="M201 5V24H184Q196 18 201 5M204 11L213 24H204ZM188 26H216L211 30H194ZM138 14Q138 21 145 21Q138 21 138 28Q138 21 131 21Q138 21 138 14"/>
    <path stroke="{gold}" stroke-width=".8" d="M42 41Q138 9 180 22"/>''',
    )
    return f"""
@media (prefers-contrast:no-preference) {{
{picker}:not(.no-query) {hub} .pk-head {{background-image:none;}}
{picker}.pv-side.pv-below-auto {hub} .pk-pv {{background-position:20px 3px,left top;}}
@container pane (width > 540px) {{
{picker}.pv-none.no-query {hub} .pk-head {{background:{wake} no-repeat 94% center / min(34%,262px) 50px;}}
}}
{log} .pk-selbar {{background:linear-gradient(95deg,{sea}20,{sea}08 68%,{gold}20);box-shadow:inset -2px 0 {gold};}}
{log} .pk-row.sel:not(.off) .pk-detail .t {{color:{ink};}}
{log} .pk-row.sel:not(.off) .pk-fact.c1 {{color:{gold};}}
{log} .pk-row.sel:not(.off) .pk-fact.c0 {{color:{sea};}}
{picker} {hub} .pk-tab.on {{color:{sea};}}
}}
"""


def review(dark: bool) -> str:
    tide, brass, amber = ("#91deeb", "#ffda93", "#ffb45c") if dark else ("#006271", "#834811", "#8f4203")
    text, leaf = ("#f2f6ff", "#172941") if dark else ("#202c41", "#eff7ff")
    strip = f"{ROOT} .sf-chat-reader .sf-tool.st-ask .sf-tool-ask.strip"
    plan = f'{ROOT} [data-role="omp.overlay.planReview"]'
    quill = drawing(
        38,
        24,
        f'''
    <path stroke="{brass}" stroke-width=".9" d="M1 22Q12 20 33 3Q31 11 24 13L26 10L19 15Q13 17 8 20M4 20L7 22L9 19L7 18Z"/>
    <path fill="{brass}" d="M8 18Q12 9 24 6L21 10L27 5L36 1Q19 15 8 18Z"/>
    <path stroke="{tide}" stroke-width=".8" d="M9 22Q16 18 24 20T37 19"/>''',
    )
    return f"""
@media (prefers-contrast:no-preference) {{
{ROOT} [data-role="omp.ask.question"] > :first-child,
{ROOT} [data-role="omp.ask.form"] [data-role="omp.ask.label"] {{color:{brass};}}
{ROOT} [data-role="omp.ask.options"] .sf-item.sel:not(.off),
{plan} [data-role="omp.plan.toc"] .sf-item.sel {{background:linear-gradient(95deg,{tide}26,{tide}09);box-shadow:inset 2px 0 {tide};color:{text};}}
{plan} .sf-doc-card:not(:hover):not(:focus-within) {{box-shadow:inset 2px 0 {brass};}}
{plan} [data-role="omp.plan.note"] {{border-color:{brass}65;background:linear-gradient(105deg,{brass}20,{brass}0a);box-shadow:inset 2px 0 {brass};}}
{strip} {{background:linear-gradient(99deg,{amber}32,{amber}12 58%,{amber}22);border-color:{amber}8a;box-shadow:inset 2px 0 {amber};}}
{strip} .sf-tool-ask-text {{color:{text};}}
{strip} .sf-tool-ask-btn:not(:hover):not(:focus-visible):not(:active) {{color:{text};background:{leaf};box-shadow:inset 0 0 0 1px {amber}99;}}
@container pane (width > 1060px) {{
{plan} [data-role="omp.plan.note"] {{position:relative;}}
{plan} [data-role="omp.plan.note"]::after {{content:"";position:absolute;right:-43px;top:1px;width:38px;height:24px;background:{quill} no-repeat;pointer-events:none;}}
}}
}}
"""


def render(mode: str) -> str:
    dark = mode == "dark"
    return "".join(layer(dark) for layer in (pending, tray, reports, agents, logbook, review))
