"""分汊：桌面 Reader 的会话与模型选择、用量、压缩和回退。"""
from . import image


def _picture(w: int, h: int, paths: str) -> str:
    xml = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="none" stroke-width=".8" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>'
    return image(xml)


def render(mode: str) -> str:
    dark = mode == "dark"
    ink, quiet, sea, brass, jade, wash, depth = (
        ('#ebf4ff', '#bccde2', '#89dfe8', '#ffd48a', '#86e0ba', '#203b50', '#15283d') if dark else
        ('#152d45', '#3d526a', '#126679', '#874809', '#176347', '#d2e9f3', '#e8f2fa'))
    flight = _picture(362, 50, f'''
    <path fill="{sea}" opacity=".09" d="M0 49C100 50 133 22 198 38S306 53 362 22Q300 65 196 43C129 31 110 55 0 49"/>
    <g stroke="{sea}" opacity=".67"><path d="M1 49C87 50 146 26 191 37S305 60 360 20M70 48C132 40 154 29 200 40S268 51 298 46M267 47Q307 46 335 36"/>
    <path stroke-dasharray="1 5" d="M114 38Q153 24 186 29M243 41Q293 48 326 34"/></g>
    <path stroke="{brass}" d="M109 47C181 43 221 29 302 7M196 36L201 31 202 24M239 25L243 17" opacity=".7"/>
    <path fill="{brass}" d="M189 41Q200 40 201 32Q201 40 213 41Q202 41 201 49Q200 41 189 41M155 27l1 3 4 1-4 1-1 3-1-3-4-1 4-1Z"/>
    <g fill="{ink}"><path d="M212 15Q225 12 230 17Q234 10 245 6Q235 13 232 19L235 19L230 21Q226 16 212 15M176 23Q182 20 188 23Q191 20 200 19Q192 22 190 26L187 25Q184 22 176 23"/></g>
    <path fill="{brass}" d="M246 32Q261 22 272 24Q277 13 294 3Q281 18 277 26L284 25L274 31L270 29Q260 27 246 32"/>
    <path stroke="{ink}" d="M250 32Q263 28 273 33L279 31M274 23Q279 14 287 9"/>''')
    arc = _picture(362, 50, f'''
    <g stroke="{sea}" opacity=".74">
    <path d="M1 49C150 44 194 27 256 28Q328 29 361 48M113 48Q168 40 204 40T313 50"/>
    <path d="M177 50A72 72 0 0 1 305 50M187 50A63 63 0 0 1 295 50" opacity=".66"/>
    <path stroke-dasharray=".5 5" stroke-width="2" d="M183 50A66 66 0 0 1 299 50"/></g>
    <g stroke="{brass}"><path d="M241 3V18M216 11L219 18M263 11L261 18M214 46L298 9"/>
    <circle cx="253" cy="29" r="5"/></g>
    <path fill="{ink}" d="M253 23Q253 29 265 29Q253 30 253 38Q252 29 242 29Q252 28 253 23"/>
    <path fill="{brass}" d="M213 46L255 29 226 45ZM300 8L272 24 260 27Z"/>''')
    ripple = _picture(240, 12, f'''<path stroke="{sea}" opacity=".63" d="M1 11Q75 12 132 6T238 10M84 11Q145 6 180 9"/>
    <path fill="{brass}" d="M149 0Q149 6 160 6Q149 6 149 12Q148 6 138 6Q148 6 149 0"/>''')
    fin = _picture(10, 26, f'<path fill="{brass}" d="M1 0Q2 12 9 13Q2 14 1 26Z"/>')
    # 月历只作题花，不代替原生用量图表。
    almanac = _picture(330, 50, f'''
    <g stroke="{sea}"><path opacity=".66" d="M1 49Q65 49 124 30T245 30T329 44M88 44Q131 32 152 33M221 32Q249 35 281 46"/>
    <path opacity=".5" stroke-dasharray="1 5" d="M70 40Q176 -18 289 45"/>
    <path d="M171 49Q179 26 207 36L222 45M150 50Q167 37 179 37M205 42L213 49"/></g>
    <path stroke="{brass}" d="M110 23L112 30M248 23L244 30M179 4V10M180 42V49M158 27H140M199 27H217"/>
    <path fill="{brass}" d="M175 12.54C156 18 164 46 183 41.46Q191 39 193.46 31C179 40 166 25 175 12.54M212 20Q212 27 222 27Q212 27 212 34Q211 27 203 27Q211 27 212 20"/>
    <path stroke="{ink}" d="M175 12.54A15 15 0 0 1 193.46 31M182 10A17 17 0 0 1 196 24M134 43Q157 36 167 37M183 40Q201 38 245 46" opacity=".7"/>''')

    def thread(reverse: bool) -> str:
        return _picture(182, 16, f'''
        <g transform="{'translate(182 0) scale(-1 1)' if reverse else 'translate(0 0)'}">
        <path stroke="{sea}" opacity=".6" d="M0 8C63 8 69 0 102 6S163 13 182 8M27 9Q62 8 97 11T164 8"/>
        <path stroke="{brass}" d="M76 13C113 14 137 1 167 8"/>
        <path fill="{brass}" d="M163 2Q163 8 173 8Q163 8 163 14Q162 8 154 8Q162 8 163 2"/></g>''')

    # Tern 的旧版选择器没有专用 data-role；只匹配已知标题，不覆盖其他面板。
    root = 'html.tn-themed:not(.tn-phone) .tn-stage .sf-chat-reader'
    sheet = (
        '.pk-sheet:is([aria-label="Models"],[aria-label="History"],[aria-label="Session tree"],'
        '[aria-label="Resume session"],[aria-label^="Search sessions"],'
        '[aria-label^="Search, @"],[aria-label^="Search all sessions"])'
    )
    wide = f'{root} .sf-picker:not(.narrow,.filtering,.pv-below-auto) {sheet}'
    return f'''/* 分汊：金签是候选，绿勾是当前项。 */
/* 原生会话行高 54px。警告和标题共用一个文本节点，超过三行时可单独滚动。 */
{root} .pk-confirm:has(> [data-v="delete-confirm"]) > .pk-ct {{
    white-space: normal;
    overflow-wrap: anywhere;
    line-height: 16px;
    max-height: 48px;
    overflow-y: auto;
    /* 滚动条借用按钮前 10px 间隙，不占文字宽度。 */
    padding-right: 8px;
    margin-right: -8px;
}}
@media (prefers-contrast:no-preference) {{
{root} .sf-picker {sheet} {{
    .pk-selbar {{
        background: {fin} left center / 10px 26px no-repeat,linear-gradient(105deg,{wash},{depth});
        border-radius: 4px 12px 12px 4px;
    }}
    .pk-row.sel:not(.off) :is(.pk-label,.pk-label .name), .pk-pv-slot [data-role="omp.picker.title"] {{
        color: {brass};
    }}
    .pk-row.sel:not(.off) :is(.pk-detail,.pk-fact,.pk-label .dir,.pk-detail .t,.pk-chip,.pk-detail .dir) {{
        color: {quiet};
    }}
    .pk-row.cur .pk-cur {{
        color: {jade};
        background-color: {jade}18;
        border-radius: 50%;
        box-shadow: 0 0 0 2px {jade}18;
    }}
    .pk-row mark.sf-mark {{
        color: {ink};
        background-color: {sea}33;
    }}
    .pk-gl, .pk-pv-slot .sf-section-head, .pk-head .pk-ic {{
        color: {sea};
    }}
    .pk-pv {{
        background: linear-gradient(155deg,{sea}0c,transparent 44%);
    }}
    .pk-g.on::before {{
        background: {sea}88;
    }}
    .pk-head {{
        background: {ripple} 80% bottom / min(41%,240px) 12px no-repeat;
    }}
}}
{wide} .pk-head:not(:has(.q)) {{
    background-image: {flight};
    background-position: 83% bottom;
    background-size: min(37%,362px) 50px;
}}
{wide}[aria-label="Models"] .pk-head:not(:has(.q)) {{
    background-image: {arc};
}}
html.tn-themed:not(.tn-phone) .tn-stage .tv.covered:has(.tv-cover .sf-chat-reader .sf-picker.sz-screen.lay-cards)::before {{
    mask-image:linear-gradient(transparent,transparent);
}}
{root} :is([data-role="omp.overlay.usage"],[data-role="omp.overlay.sessionInfo"]) {{
    .sf-ov-head {{
        background-image: {almanac};
        background-position: 93% bottom;
        background-size: min(55%,330px) 50px;
        background-repeat: no-repeat;
    }}
    .sf-ov-ic, [data-role="omp.usage.section.title"], [data-role="omp.info.group"] > .sf-section-head {{
        color: {sea};
    }}
    [data-role="omp.usage.stats"], [data-role="omp.info.identity"] {{
        background:linear-gradient(110deg,{sea}0e,{sea}03 60%,{brass}08);
        border-radius:17px 6px 17px 6px;
    }}
    [data-role="omp.usage.stat.label"], [data-role="omp.usage.stat.sub"], [data-role="omp.usage.reset"] {{
        color: {quiet};
    }}
    [data-role="omp.info.total"] .sf-kv-v {{
        color: {brass};
    }}
}}
{root}.sf-main [data-role="omp.compaction"] {{
    > .sf-section-head::before {{
        height: 16px;
        background: {thread(False)} right center / min(100%,182px) 16px no-repeat;
    }}
    > .sf-section-head::after {{
        height: 16px;
        background: {thread(True)} left center / min(100%,182px) 16px no-repeat;
    }}
    > .sf-section-head .sf-head {{
        background-color: {depth};
        box-shadow: inset 0 0 0 1px {sea}40;
    }}
    > .sf-section-head .sf-t-muted, [data-role="omp.compaction.caption"] {{
        color: {quiet};
    }}
    > .sf-section-head :is(.sf-t-mono,.sf-chev) {{
        color: {sea};
    }}
    > .sf-section-head:hover .sf-head {{
        box-shadow: inset 0 0 0 1px {sea};
    }}
}}
html.tn-themed:not(.tn-phone) .tn-stage .tv.covered:has(.tv-cover .sf-main.sf-chat-reader[data-surface="omp.rewind"])::before {{
    mask-image:linear-gradient(90deg,black calc(50% - 615px),transparent calc(50% - 460px),transparent calc(50% + 460px),black calc(50% + 615px));
}}
{root}.sf-main[data-surface="omp.rewind"] {{
    [data-mark="drop"] {{
        opacity: .63;
    }}
    [data-mark="pick"], .sf-card[data-role="omp.user"][data-mark="pick"] > .sf-card-body {{
        outline-color: {sea};
    }}
    [data-role="omp.rewind.here"] .sf-t-accent {{
        color: {sea};
    }}
    [data-role="omp.rewind.here"] .sf-t-dim {{
        color: {brass};
    }}
    [data-role="omp.rewind.branch.head"] {{
        color: {quiet};
    }}
}}
}}
@media (prefers-contrast:more) {{
{root} .sf-picker {sheet} .pk-selbar {{
    background:{depth};
    box-shadow:inset 0 0 0 2px {sea};
}}
}}
'''
