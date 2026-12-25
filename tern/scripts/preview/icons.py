"""流光工具栏、文件树和文件管理器图标。"""
from collections import Counter
from itertools import groupby
import json
from pathlib import Path

from . import image


ASSETS = Path(__file__).with_name('icons')
BAR = 'html.tabs-h.lay-tiles:not(.tn-phone) #tabbar'
RAIL = f'{BAR} .tb-tabs'


def render(mode: str, colors: dict) -> str:
    artwork = json.loads((ASSETS / f'{mode}.json').read_text(encoding='utf-8'))
    return _toolbar(artwork) + _file_icons(artwork)


def _toolbar(artwork):
    tools = f'{BAR} .tb-tools > '
    buttons = {
        tools + '.tn-files-t[aria-pressed="false"]': ('mi-folder', '22px'),
        tools + '.tn-files-t[aria-pressed="true"]': ('mi-folder-open', '22px'),
        tools + '.tb-find': ('search', '22px'),
    }
    pane = f'{RAIL} .tt:not(.working, .leaving, [data-tc]) > .fc > .tn-face[data-program="shell"]:not(:only-child, .g, [data-icon], [data-st])'
    # 两枚分屏按钮没有独立类名，只匹配文件按钮和查找之间的原生组合。
    splits = tools + '.tn-files-t + .icon-btn'
    buttons.update({
        '.ft .ft-gl': ('mi-folder', '14px'),
        '.ft .ft-tc': ('chev', '12px'),
        '.ft .ft-opt': ('pin', '16px'),
        '.ft .ft-hb.ft-rv:not(.ft-opt, .ft-plugin)': ('more', '16px'),
        '.ft .ft-hide': ('sidebar', '16px'),
        '.ex-bar .ex-crumb-sep': ('chev-r', '11px'),
        '.ex-bar .ex-git-ico': ('branch', '14px'),
        '.ex-bar .ex-search-ico': ('search', '13px'),
        '.ex-col-row > .ex-col-chev': ('chev-r', '12px'),
        splits + ':has(+ .icon-btn + .tb-find)': ('split', '19px'),
        splits + ' + .icon-btn:has(+ .tb-find)': ('split-down', '19px'),
        tools + '.tb-cmdk': ('command', '19px'),
        tools + '.tb-prefs': ('gear', '18px'),
        f'{BAR} #tn-ib-badge-bar': ('bell', '19px'),
        pane + ':not(.lead)': ('pane', '100%'),
        pane + '.lead': ('pane-lead', '100%'),
    })
    # 保留宿主的禁用、按下、危险操作和插件按钮语义，不按按钮序号猜用途。
    for label, name in {
        'Home': 'home', 'Back': 'back', 'Forward': 'forward', 'Up': 'arrow-up',
        'Recursive search': 'list-tree', 'Clear filter': 'x',
        'Grid view': 'grid', 'List view': 'list', 'Columns view': 'columns',
        'Gallery view': 'cards', 'Sort and group': 'sliders', 'Show hidden files': 'eye',
        'New folder': 'folder-plus', 'Toggle preview': 'dock-right', 'Close preview': 'x',
        'Copy': 'copy', 'Cut': 'scissors', 'Duplicate': 'stack', 'Open Beside': 'split',
        'Open Terminal Here': 'terminal', 'Copy Path': 'link', 'Open Git Block': 'branch',
    }.items():
        buttons[f'.ex-root button[aria-label="{label}"]:has(> svg.ico)'] = (name, '16px')
    rules = []
    for selector, (name, size) in buttons.items():
        if size != '100%':
            size = f'calc({size} + var(--chord-grow, 0px))'
        art = image(artwork[name])
        rules.append(f'''    {selector} {{ background-image: {art}; background-size: {size} {size};
        background-position: center; background-repeat: no-repeat; }}
    {selector} > svg.ico {{ opacity: 0; }}''')
    return '@media (prefers-contrast: no-preference) {\n' + '\n'.join(rules) + '\n}\n'


def _attrs(field, op, values):
    flag = ' i' if field == 'title' else ''
    return ':is(' + ','.join(f'[{field}{op}{json.dumps(v, ensure_ascii=False)}{flag}]' for v in values) + ')'


def _matches():
    # 表内顺序决定同优先级规则的覆盖关系：语言、文件各自先扩展名后全名，复合后缀由短到长。
    rows = json.loads((ASSETS / 'matches.json').read_text(encoding='utf-8'))
    ordinary = '.ft .ft-row:not(.link, .denied) > '
    for kind, entries in groupby(rows, key=lambda row: row[0]):
        if kind in ('closed', 'open'):
            opened = kind == 'open'
            state = 'true' if opened else 'false'
            base = f'.ft-ic[data-kind="dir"][data-open="{state}"]'
            ancestor = '.anc' if opened else ':not(.anc)'
            yield 'mi-folder-open' if opened else 'mi-folder', [
                '.ft ' + base, f'.ex-col-row:has(> .ex-col-chev){ancestor} > .ex-row-ico',
            ]
            # 链接和拒绝访问的右下角由宿主绘制，不与目录徽记重叠。
            for _, name, keys in entries:
                yield name, [ordinary + base + _attrs('data-name', '=', keys)]
            continue

        # 未命中时由宿主区分普通文件和可执行文件。
        base = ordinary + '.ft-ic[data-kind="file"]'
        op = '=' if kind == 'name' else '$='
        for _, name, keys in entries:
            names = keys if kind == 'name' else ['.' + key for key in keys]
            tree = _attrs('data-ext', '=', keys) if kind == 'ext' else _attrs('data-name', op, names)
            titles = _attrs('title', op, names)
            yield name, [
                base + tree,
                f'.ex-tile{titles} > .ex-tile-art > .ex-tile-ico',
                f'.ex-strip-item{titles} > .ex-strip-art > .ex-strip-ico',
            ]


def _file_icons(artwork):
    # 普通列表没有类型属性。保留宿主符号，用一笔水纹衔接，不动缩略图、Git 和链接角标。
    rules = [f'''    .ex-row-ico, .ex-tile-ico, .ex-strip-ico {{
        color: var(--t1);
        background: {image(artwork['wake'])} center / contain no-repeat;
    }}''']
    bindings = list(_matches())
    repeated = {name: image(artwork[name])
                for name, count in Counter(n for n, _ in bindings).items() if count > 1}
    for name, selectors in bindings:
        art = f'var(--flow-{name})' if name in repeated else image(artwork[name])
        selector = ',\n    '.join(selectors)
        hidden = ',\n    '.join(s + ' > svg.ico' for s in selectors)
        rules.append(f'''    {selector} {{
        background-image: {art};
        background-size: contain; background-position: center; background-repeat: no-repeat;
    }}
    {hidden} {{ opacity: 0; }}''')
    definitions = '\n'.join(f'    --flow-{name}: {art};' for name, art in repeated.items())
    return '@media (prefers-contrast: no-preference) {\n.ft, .ex-root {\n' + definitions + '\n}\n' + '\n'.join(rules) + '\n}\n'
