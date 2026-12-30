"""Desktop Reader tool output, file changes, search and task lists."""
from . import image as svg_url

READER = 'html.tn-themed:not(.tn-phone) .sf-main.sf-chat-reader'
TOOL = READER + ' .sf-tool'


def image(w: int, h: int, paths: str) -> str:
    art = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" fill="none" stroke-linejoin="round" stroke-linecap="round">{paths}</svg>'
    return svg_url(art)


def command_output(dark: bool) -> str:
    sea, gold, red = ('#94d4df', '#f2cd8f', '#ff9086') if dark else ('#22667b', '#8a5116', '#b33835')
    run = TOOL + ' [data-role="omp.run"]'
    gauge = image(12, 64, f'''<path d="M2 14H10M2 30H6M2 46H6M2 62H6" stroke="{sea}" opacity=".62" stroke-width=".8"/>
    <circle cx="10" cy="14" r="1.2" fill="{sea}"/>''')
    needle = image(13, 24, f'''<path d="M7 0V6L3 10L7 21L11 10L7 6" stroke="{gold}" stroke-width=".9"/>
    <path d="M3 10H11L7 21Z" fill="{gold}"/>''')
    rock = image(132, 24, f'''<path d="M2 14C28 14 28 19 49 14M24 19Q38 21 58 16M65 18Q80 12 99 16T131 15M90 20H106" stroke="{sea}" stroke-width=".8" opacity=".72"/>
    <path d="M37 15L50 11L56 4L61 13L67 10L83 15M49 17L56 4L54 14M58 15L67 10L64 14" stroke="{red}"/>
    <path d="M56 4L61 13L54 14Z" fill="{red}" fill-opacity=".55"/>
    <path d="M34 12Q42 6 47 9M66 6Q72 2 78 8" stroke="{sea}"/><circle cx="45" cy="5" r="1" fill="{sea}"/>''')
    # Draw the old anchor on the row. Both pseudos of the state belong to Tern.
    anchor = image(132, 24, f'''<path d="M2 11C24 10 26 18 44 13S58 5 66 6M15 16Q40 22 59 14M83 15Q101 11 130 15M80 18H110M62 21H91" stroke="{sea}" stroke-width=".8"/>
    <g stroke="{gold}" stroke-width="1.25"><circle cx="69" cy="5" r="2.3"/><path d="M69 8V19M64 9H74M60 13Q69 25 78 13M60 16V12L64 13M78 16V12L74 13"/></g>''')
    foot = run + ' > [data-role="omp.run.foot"]'
    return f'''
{run} > .sf-code:first-child {{background:{needle} no-repeat left 2px;}}
{run} > .sf-table {{box-shadow:inset 0 1px 0 transparent;}}
{run} > .sf-ansi {{--omp-border:transparent;background:{gauge} repeat-y left top;}}
{run} > .sf-ansi .sf-ansi-more {{color:{gold};}}
{run} .sf-tbl-h {{color:{gold};background-color:{gold}12;}}
{run} .sf-tbl-c:first-child {{color:{sea};}}
{run} .sf-tbl-body .sf-tbl-row:hover .sf-tbl-c {{background-color:{sea}1e;}}
{foot}:has([data-role="omp.run.state"][data-tone="error"]) {{background:{rock} no-repeat 95px center / 116px 21px;}}
{TOOL}.st-cancelled [data-role="omp.run.foot"] {{background:{anchor} no-repeat 95px center / 116px 21px;}}
{TOOL}.st-cancelled [data-role="omp.run.state"] {{color:{sea};}}
'''


def files(dark: bool) -> str:
    gold, sea, plus, minus, ink = (
        ('#f5d08f', '#96d8e5', '#81d8bc', '#ff9992', '#0b1220') if dark else
        ('#8e5013', '#226579', '#216c5c', '#a82f32', '#edf4fb'))
    bead = image(22, 16, f'''<path d="M7 1L11 8L7 15L3 8Z" stroke="{gold}" fill="{ink}"/>
    <path d="M3 8H11L7 15Z" fill="{gold}"/><path d="M11 8H18" stroke="{gold}" stroke-width=".8"/>
    <circle cx="7" cy="6" r="1" fill="{gold}"/>''')
    head = TOOL + ' .sf-section:has(.sf-diff) > .sf-section-head'
    chip = TOOL + ' [data-role="omp.tool.file"]'
    return f'''
{head} {{position:relative;}}
{head}::before {{content:"";position:absolute;left:-22px;top:0;width:22px;height:16px;pointer-events:none;background:{bead} no-repeat;}}
{head} .sf-t-path, {TOOL} .sf-tool-target.path .name {{color:{gold};}}
{TOOL} .sf-dl.del > .sf-dg {{color:{minus};}}
{TOOL} .sf-dl.add > .sf-dg {{color:{plus};}}
{TOOL} .sf-dsep .fn {{color:{sea};}}
{chip}:not(:hover) {{background-color:{sea}0d;border-color:{sea}33;}}
{chip} .sf-t-path {{color:{sea};}}
{chip} .sf-t-muted {{color:{gold};}}
{TOOL}.st-error .sf-tool-line:has(.sf-tool-target.path) .sf-tool-note {{color:{minus};}}
{TOOL} .sf-code.numbers .sf-gut {{color:{sea};}}
{TOOL} .sf-tool-more .n {{color:{gold};}}
'''


def card_headers(dark: bool) -> str:
    # Tern paints the header rule and the done title with the same ink.
    title = '#e2b268' if dark else '#1e3fa8'
    return ''.join(f'''
{TOOL}.card:not(.sf-work):has({kind}) > .sf-tool-head:not(:hover) {{--meryu-line:transparent;}}
{TOOL}.card:not(.sf-work):has({kind}) > .sf-tool-head .sf-tool-title {{--meryu-line:{title};}}
''' for kind in ('[data-role="omp.run"]', '.sf-diff', '.sf-code.numbers', '.sf-checklist.full',
                 '[data-role="omp.tool.diagnostic"]', '[data-role="omp.tool.sources"]'))


def search_results(dark: bool) -> str:
    gold, sea, red, amber, dim = (
        ('#f9d18a', '#93d9e4', '#ff9286', '#ffbf76', '#9aafc6') if dark else
        ('#874905', '#185f78', '#aa302d', '#8f5308', '#465b77'))
    file = TOOL + ' [data-role="omp.tool.file"]'
    diag = TOOL + ' [data-role="omp.tool.diagnostic"]'
    web = TOOL + ' [data-role="omp.tool.source"]'
    tick = image(14, 16, f'''<path d="M0 8H10M4 4L6 8L4 12L2 8Z" stroke="{gold}" stroke-width=".85"/>
    <circle cx="12" cy="8" r="1" fill="{sea}"/>''')
    return f'''
{TOOL}:has(.sf-tool-target.query, .sf-tool-target.pattern) .sf-tool-meta {{color:{dim};}}
{file} .sf-t-path .dir {{color:{dim};}}
{file} [data-role="omp.tool.chip"] {{color:{gold};background-color:{gold}14;}}
{file} .sf-mt-fill {{background:linear-gradient(90deg,{sea},{sea} 75%,{gold});}}
{TOOL} .sf-code.matches .sf-ln.mk > .sf-gut {{color:{gold};}}
{TOOL} .sf-code.matches .sf-ln.mk {{background:linear-gradient(90deg,{sea}0f,transparent 60%);}}
{TOOL} .sf-code.matches .sf-ln.mk > .sf-gut::after {{content:"";position:absolute;left:-15px;top:0;width:14px;height:16px;pointer-events:none;background:{tick};}}
{TOOL} .sf-code.matches .sf-ln.mk > .sf-gut {{position:relative;}}
{diag} .sf-t-muted {{color:{sea};}}
{diag} [data-role="omp.tool.chip"] {{color:{dim};background-color:{dim}11;}}
{diag}:has(.sf-t-error) {{background:linear-gradient(90deg,{red}17,transparent 75%);}}
{diag}:has(.sf-t-warning) {{background:linear-gradient(90deg,{amber}17,transparent 75%);}}
{web}:not(:hover) {{background:linear-gradient(115deg,{sea}10,transparent 80%);border-color:{sea}33;}}
{web} .sf-t-link {{color:{sea};}}
{web} .sf-badge, {TOOL}:has([data-role="omp.tool.sources"]) .sf-fnref {{color:{gold};background-color:{gold}14;}}
'''


def checklist(dark: bool) -> str:
    gold, sea, dim = ('#f6d598', '#91d6df', '#a5b5ca') if dark else ('#884d0c', '#16647a', '#475f78')
    flag = image(46, 24, f'''<path d="M9 1V15M10 3Q15 0 21 5Q16 4 10 8Z" stroke="{gold}"/>
    <path d="M9 3L18 4L9 6ZM4 13H14L11 17H7Z" fill="{gold}"/>
    <path d="M1 16Q6 19 13 16T28 15T43 12M4 20Q12 21 20 18T36 17" stroke="{sea}" stroke-width=".85"/>
    <circle cx="33" cy="11" r="1" fill="{sea}"/>''')
    ck = READER + ' .sf-checklist'
    return f'''
{ck} .sf-ck-phase:has(.st-active) .sf-ck-ph .n, {ck} .sf-ck-rh .n {{color:{sea};}}
{ck} .sf-ck-item.st-active .sf-ck-t {{color:{gold};}}
{ck}.full .sf-ck-phase .sf-ck-item.st-active {{position:relative;}}
{ck}.full .sf-ck-phase .sf-ck-item.st-active::before {{content:"";position:absolute;pointer-events:none;left:-46px;top:0;width:46px;height:24px;background:{flag};}}
{ck} .sf-ck-item.st-pending .sf-ck-t {{color:{dim};}}
{ck}.reminder .sf-ck-items:has(.st-active) {{border-color:{sea};}}
'''


def render(mode: str) -> str:
    dark = mode == "dark"
    layers = (card_headers, command_output, files, search_results, checklist)
    return '@media (prefers-contrast:no-preference) {\n' + ''.join(layer(dark) for layer in layers) + '}\n'
