"""星图 Vista Base，只装饰原生命令面板。"""
from pathlib import Path

from . import image

ART = Path(__file__).with_name('chart')
PANEL = '.tn-pal > .tn-cmdk'
ROW = f'{PANEL} .tn-pl-item[aria-selected="true"]:not(.danger)'


def drawing(width, height, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" preserveAspectRatio="none" fill="none">{body}</svg>'
    return image(svg)


def motion_css():
    # 只在进入时起效，旧行失选即撤销，避免快速连按留下多个亮点。
    targets = f'''{ROW} > .ck-hint .kbd,
    {PANEL} .tn-pl-scopes .tn-pl-scope[aria-selected="true"]'''
    return f'''@keyframes chartCatch {{
    from {{ opacity: .72; }}
    to {{ opacity: 1; }}
}}
@media (prefers-contrast: no-preference) {{
    {targets} {{ animation: chartCatch 120ms ease-out; }}
}}
@media (prefers-reduced-motion: reduce) {{
    {targets} {{ animation: none; }}
}}
'''


def orbit_css(line):
    scope = f'{PANEL} .tn-pl-scopes .tn-pl-scope[aria-selected="true"]'
    target = scope + '::before'
    spark = drawing(14, 6, f'<path fill="{line}" d="M0 3Q10 3 11 0Q11 3 14 3Q11 3 11 6Q10 3 0 3"/>')
    return f'''@keyframes chartOrbit {{
    from {{ width: 40%; }}
    to {{ width: 84%; }}
}}
@media (prefers-contrast: no-preference) {{
    {scope} {{ position: relative; }}
    {target} {{
        content: "";
        position: absolute;
        left: 0;
        top: 100%;
        margin-top: -6px;
        width: 0px;
        height: 6px;
        background-image: {spark};
        background-size: 10px 5px;
        background-position: right bottom;
        background-repeat: no-repeat;
        pointer-events: none;
        animation: chartOrbit 340ms ease-out;
    }}
}}
@media (prefers-reduced-motion: reduce) {{
    {target} {{ animation: none; }}
}}
'''


def unfold_css(layers):
    opened = '.tn-pal:not([hidden]) > .tn-cmdk'
    edges = []
    for layer, side, pseudo, delay in zip(layers, ('top', 'bottom'), ('before', 'after'), (0, 65)):
        edges.append(f'''    {opened}::{pseudo} {{
        content: "";
        position: absolute;
        pointer-events: none;
        {side}: 0;
        left: 0;
        width: 100%;
        height: 80px;
        background-image: {layer};
        background-size: 640px 80px;
        background-position: center;
        background-repeat: no-repeat;
        animation: chartUnfold 360ms ease-out {delay}ms both;
    }}
''')
    return f'''@keyframes chartUnfold {{
    from {{ left: 50%; width: 0px; }}
    to {{ left: 0px; width: 100%; }}
}}
@media (prefers-contrast: no-preference) {{
{''.join(edges)}}}
@media (prefers-reduced-motion: reduce) {{
    {opened}::before, {opened}::after {{ animation: none; }}
}}
'''


def leap_parts(body):
    water, rest = body.split('<!--layer:splash-->\n')
    spray, rest = rest.split('<!--layer:water-->\n')
    edge, fish = rest.split('<!--layer:fish-->\n')
    return water, spray, edge, fish


def splash_css(line, sky):
    body = (ART / 'leap-empty.svg.inc').read_text(encoding='utf-8').format(line=line, sky=sky)
    water, spray, edge, fish = leap_parts(body)
    target = f'{PANEL} .tn-pl-list:has(> .tn-pl-empty.ck-empty)'
    waves = drawing(420, 90, water + edge)
    drops = drawing(420, 90, f'<g fill="{sky}">{spray}</g>')
    return f'''@keyframes chartLeap {{
    from {{ top: 45px; left: -16px; opacity: 0; }}
    to {{ top: 27px; left: 0px; opacity: 1; }}
}}
@keyframes chartSplash {{
    from {{ top: 36px; opacity: 0; }}
    to {{ top: 27px; opacity: 1; }}
}}
@media (prefers-contrast: no-preference) {{
    {target} {{ position: relative; }}
    {target} > .tn-pl-empty.ck-empty {{ background: {waves} center 27px / 298px 64px no-repeat; }}
    {target}::before, {target}::after {{
        content: "";
        position: absolute;
        pointer-events: none;
        width: 100%; height: 64px; top: 27px; left: 0px; margin-top: 6px;
        background-size: 298px 64px;
        background-position: center;
        background-repeat: no-repeat;
    }}
    {target}::before {{ background-image: {drawing(420, 90, fish)}; animation: chartLeap 420ms ease-out both; }}
    {target}::after {{ background-image: {drops}; animation: chartSplash 270ms ease-out 240ms both; }}
}}
@media (prefers-reduced-motion: reduce) {{
    {target}::before, {target}::after {{ animation: none; }}
}}
'''


def render(mode: str, colors: dict, header: str, mark: str) -> str:
    line = colors['lineSoft']
    sky = colors['optic' if mode == 'dark' else 'prismA']

    def art(name):
        return (ART / f'{name}.svg.inc').read_text(encoding='utf-8').format(line=line, sky=sky)

    layers = [drawing(640, 80, art(f'prism-{side}')) for side in ('top', 'bottom')]
    cap = art('cleave-keycap')
    quiet = drawing(60, 18, f'<g opacity=".28">{cap}</g>')
    stroke = ROW + '::after'
    return f'''@keyframes chartWrite {{
    from {{ width: 0px; }}
    to {{ width: 216px; }}
}}
@media (prefers-contrast: no-preference) {{
    {PANEL} > .ck-top {{ background-image: {header}; background-position: center bottom; background-size: 100% 17px; background-repeat: no-repeat; }}
    {PANEL} .tn-pl-scopes .tn-pl-scope[aria-selected="true"] {{
        background-image: {drawing(60, 24, art('eclipse-scope'))};
        background-size: 100% 100%; background-repeat: no-repeat;
    }}
    {PANEL} .tn-pl-item:not(.danger) > .ck-hint .kbd {{
        background-image: {quiet}; background-size: 100% 100%; background-repeat: no-repeat;
    }}
    {ROW} > .ck-hint .kbd {{ background-image: {drawing(60, 18, cap)}; color: {line}; }}
    {ROW} > .ck-ic:not(.deck) > svg.ico {{ stroke: {line}; }}
    {PANEL} > .ck-foot > span > .kbd {{
        background-image: {drawing(18, 18, art('calyx-footer'))};
        background-size: 100% 100%; background-repeat: no-repeat;
    }}
    {stroke} {{
        content: ""; position: absolute; pointer-events: none;
        left: 0; top: 50%; margin-top: -20px; height: 40px; width: 216px;
        background: {mark} left center / 216px 40px no-repeat;
        animation: chartWrite 260ms ease-out;
    }}
}}
@media (prefers-reduced-motion: reduce) {{
    {stroke} {{ animation: none; }}
}}
''' + motion_css() + orbit_css(line) + unfold_css(layers) + splash_css(line, sky)
