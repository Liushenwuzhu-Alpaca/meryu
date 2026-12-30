"""Desktop Reader media and equations, plus Spine and Console cues."""
from . import image as svg_url

DESK = 'html.tn-themed:not(.tn-phone) '
READER = DESK + '.sf-main.sf-chat-reader'


def palette(dark: bool) -> tuple[str, str, str]:
    return ('#f4d298', '#92dae4', '#b2c5db') if dark else ('#884b13', '#15627a', '#485f78')


def image(w: int, h: int, drawing: str) -> str:
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" stroke-linecap="round" stroke-linejoin="round">{drawing}</svg>'
    return svg_url(svg)


def attachments(dark: bool) -> str:
    gold, ice, ink = palette(dark)
    # Slide a print under two leaves. Never tint the photograph itself.
    title = '#e2b268' if dark else '#1e3fa8'
    leaf = image(52, 27, f'''<path d="M4 26C4 8 6 5 23 5H50M7 15Q7 1 29 2" stroke="{gold}" stroke-width=".85"/>
        <path d="M4 21Q3 3 22 5Q10 6 4 21M5 1Q5 6 10 7Q5 7 4 13Q4 8 0 7Q5 6 5 1" fill="{gold}"/>
        <path d="M23 5Q32 4 37 1" stroke="{ice}"/><circle cx="41" cy="2" r="1" fill="{ice}"/>''')
    photo = READER + ' [data-role="omp.user.images"] > .sf-image:has(> .sf-img-frame)'
    chip = DESK + '.sf-dock.sf-chat-reader .sf-card[data-role="omp.composer.chip"]'
    tool = READER + ' .sf-tool:has(> .sf-tool-body > .sf-image.sf-zoom)'
    return f'''
{photo}:first-child::before, {photo}:last-child::after {{content:"";position:absolute;width:52px;height:27px;pointer-events:none;background:{leaf} no-repeat;}}
{photo}:first-child::before {{left:-8px;top:-8px;}}
{photo}:last-child::after {{right:-8px;bottom:-8px;transform:rotate(180deg);}}
{photo}:not(:hover) .sf-img-frame {{box-shadow:0 0 0 1px {gold}55,0 3px 12px {ink}11;}}
{tool}.card.st-done:not(.sf-work) > .sf-tool-head:not(:hover) {{--meryu-line:transparent;}}
{tool}.card.st-done:not(.sf-work) .sf-tool-title {{--meryu-line:{title};}}
{tool} .sf-image.sf-zoom:not(:hover) > .sf-img-frame {{box-shadow:0 0 0 1px {ice}87,3px 3px 0 {ice}2a;}}
{chip}:has(.sf-img-frame) {{background:linear-gradient(120deg,{ice}23,{ice}07);box-shadow:inset 0 0 0 1px {ice}6d;}}
{chip}:has(.sf-card-body > .sf-text:first-child) {{background:linear-gradient(120deg,{gold}29,{gold}09);box-shadow:inset 0 0 0 1px {gold}61;}}
{chip}:has(.sf-card-body > .sf-text:first-child) .sf-card-body > .sf-text:first-child {{background-color:{gold}22;}}
{chip} .sf-card-body .sf-t-dim {{color:{ink};}}
'''


def figures(dark: bool) -> str:
    gold, ice, ink = palette(dark)
    wash = '#7ac6ef1a' if dark else '#628dbc1c'
    formula = '#b1e5ed' if dark else '#104d66'
    md = READER + ' [data-role="omp.assistant"] .sf-md .md'
    drawing = md + ' .mfig:is([data-m],.sfig):not(.source,:has(> .failed))'
    # One brass joint, opposite a free arm. Keep the paper and plot palette intact.
    joint = image(72, 48, f'''<path d="M9 46V19Q9 9 20 9H70M3 28C3 15 13 2 33 2" stroke="{gold}" stroke-width=".8"/>
        <path d="M4 33C4 12 16 4 42 4M26 1L25 6M16 4L17 8M7 12L11 14M2 23L6 24" stroke="{ice}" stroke-width=".7"/>
        <circle cx="10" cy="10" r="3" stroke="{gold}"/><path d="M2 10Q10 10 10 2Q10 10 18 10Q10 10 10 18Q10 10 2 10" fill="{gold}"/>''')
    index = image(68, 25, f'''<path d="M1 14H53Q60 14 60 4M28 20Q61 20 64 2" stroke="{ice}" stroke-width=".8"/>
        <path d="M38 23L38 18M44 22L43 17M50 21L48 16M56 18L53 14M61 14L57 11M65 9L60 7" stroke="{gold}" stroke-width=".8"/>''')
    return f'''
{drawing}:not(:hover):not(:focus-within) > .mfig-body {{box-shadow:0 0 0 1px {ice}69,0 4px 12px {ink}12;}}
{drawing}::before, {drawing}::after {{content:"";position:absolute;pointer-events:none;}}
{drawing}::before {{left:-10px;top:-10px;width:72px;height:48px;background:{joint} no-repeat;}}
{drawing}::after {{right:-8px;bottom:-10px;width:68px;height:25px;background:{index} no-repeat;}}
{md} .mfig:is(.source,.m3d,:has(> .failed)) > .mfig-head {{color:{gold};background:linear-gradient(90deg,{gold}18,transparent 65%);}}
{md} .mfig > .mfig-head .btn.on {{color:{ice};}}
{md} .math-display:has(> svg) {{background:radial-gradient(ellipse 34% 50% at center,{wash},transparent);}}
{md} .math-display > svg {{color:{formula};}}
'''


def chat_styles(dark: bool) -> str:
    gold, ice, _ = palette(dark)
    sp = DESK + '.sf-main.sf-chat-spine'
    cn = DESK + '.sf-main.sf-chat-console'
    sheet = 'var(--tv-bg)'
    # A star on the thread for the question; a dark, lettered eyelet for the answer.
    star = image(28, 28, f'''<circle cx="14" cy="14" r="10.6" stroke="{gold}" stroke-width=".7"/>
        <path d="M14 1C15 12 16 13 24 14C16 15 15 16 14 27C13 16 12 15 4 14C12 13 13 12 14 1" fill="{gold}"/>
        <path d="M1 19C-1 15 22 5 26 8C30 12 3 23 1 19" stroke="{ice}" stroke-width=".75"/>
        <circle cx="24" cy="8" r="1.7" fill="{ice}"/>''')
    eye = image(28, 28, f'''<path d="M14 0V3M14 25V28M5 6A12 12 0 1 0 21 4" stroke="{ice}" stroke-width=".85"/>
        <path d="M22 2Q22 6 26 6Q22 6 22 10Q22 6 18 6Q22 6 22 2" fill="{gold}"/>''')
    return f'''
{sp}::before {{left:var(--sp-pad);background:linear-gradient(180deg,{gold}83,{ice}70 calc(100% - 120px),transparent);}}
@container pane (width >= 960px) {{
    {sp}:not(.sf-width-wide,.sf-width-full)::before {{left:40px;}}
}}
{sp} > .sf-card[data-role="omp.user"]::before {{background:{sheet} {star} center no-repeat;box-shadow:none;}}
{sp} .sf-image[data-role="omp.welcome.logo"], {sp} > .sf-tool > .sf-tool-head > .sf-tool-ic,
{sp} .sf-work-line .sf-work-ic {{background-color:{sheet};}}
{sp} > .sf-card[data-role="omp.user"] > .sf-card-body::before {{color:{gold};}}
{sp} > [data-role="omp.assistant"] > .sf-md::before {{color:{ice};background:{sheet} {eye} center no-repeat;box-shadow:none;}}
{sp} > [data-role="omp.assistant"] > .sf-md::after {{color:{ice};}}
{sp} > [data-role="omp.assistant"] > .sf-md .md :is(h1,h2) {{box-shadow:none;color:{gold};}}
{cn} > .sf-card[data-role="omp.user"] {{background:linear-gradient(90deg,{gold}24,transparent 60%);box-shadow:inset 2px 0 {gold}8a;}}
{cn} > .sf-card[data-role="omp.user"]::before {{color:{gold};}}
{cn} > [data-role="omp.assistant"] > .sf-md .md strong {{color:{ice};}}
'''


def render(mode: str) -> str:
    dark = mode == "dark"
    layers = (attachments, figures, chat_styles)
    return '@media (prefers-contrast:no-preference) {\n' + ''.join(layer(dark) for layer in layers) + '}\n'
