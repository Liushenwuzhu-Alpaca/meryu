"""Tern 原生工作区的观测窗样式。"""

from urllib.parse import quote


def _dial(v: dict) -> str:
    # 中间留给宿主的搜索、提交和勾选图标，刻度不占布局空间。
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" '
        'viewBox="-24 -24 48 48" fill="none">'
        f'<g stroke="{v["line"]}">'
        '<circle r="22.5" stroke-opacity=".55"/>'
        '<circle r="19" stroke-width="3" stroke-dasharray="1 2.316" stroke-opacity=".7"/>'
        '<path d="M0-22v6M0 22v-6M-22 0h6M22 0h-6"/></g>'
        f'<circle r="14" stroke="{v["optic"]}" stroke-opacity=".55"/>'
        f'<circle cx="15" cy="-15" r="2" fill="{v["optic"]}"/></svg>'
    )
    return 'url("data:image/svg+xml,' + quote(svg, safe="/:,=") + '")'


def surfaces(mode: str, spec: dict) -> str:
    dark = mode == "dark"
    return f'''/* 终端网格直接读取命中色，不改选区和第三类标记。 */
:root {{
    --tv-m1: rgb(from var(--warn) r g b/{24 if dark else 20}%);
    --tv-m2: rgb(from var(--meryu-optic) r g b/{36 if dark else 30}%);
}}

@media (prefers-contrast: no-preference) {{
    :root {{
        --meryu-empty-dial: {_dial(spec["vars"])};
    }}

    /* 树的导线在行本身，选区和键盘焦点在原生底板上。只叠加底纹。 */
    .ft .ft-head,
    #tn-ps .ps-bar:not(.ps-sub) {{
        background-image: var(--meryu-scale),
            linear-gradient(105deg, rgb(from var(--meryu-line) r g b/9%), transparent 65%);
        background-size: 70% 7px, 100% 100%;
        background-position: center top, center;
        background-repeat: no-repeat;
    }}

    .ft .ft-row.on:not(:active, .drop)::before {{
        background-image: linear-gradient(95deg, rgb(from var(--meryu-line) r g b/15%),
            rgb(from var(--meryu-line) r g b/3%));
    }}

    .ft .ft-row.cur:not(.s-mod, .s-stg, .s-new, .s-bad, .dim, .ign, .cut, .denied) .lbl {{
        color: var(--meryu-line);
    }}

    .ft .ft-row .lbl mark,
    #tn-ps .ps-bar:focus-within > .ico,
    html:not(.tn-phone) div.tn-find:not(.none) .find-count {{
        color: var(--meryu-optic-ink);
    }}

    /* 终端查找条需要在命中处即时避让，不改定位、大小和过渡。 */
    html:not(.tn-phone) div.tn-find,
    .ft .ft-filter:focus-within,
    body > .toast.info:not(.warn, .err, :hover) {{
        background-image: linear-gradient(105deg, rgb(from var(--meryu-optic) r g b/10%), transparent 70%);
    }}

    html:not(.tn-phone) div.tn-find {{
        box-shadow: inset 0 -2px 0 var(--meryu-line), 0 4px 12px rgb(from var(--meryu-shadow-tint) r g b/20%);
        border-radius: 6px;
        /* 终端把 none 标在查找栏上，玻璃着色会冲淡计数的错误色。 */
        &.none .find-count {{ color: var(--bad-ink); -stencil-vibrancy: none; }}
    }}

    /* 行间：文件和统计接在命令下方，原始输出保持整行可用。 */
    html:not(.tn-phone) .tn-pane .tv {{
        .sf-block:not(.failed, :hover, [data-view='raw'], [data-state='running'])::before {{
            background: rgb(from var(--meryu-line) r g b/48%);
            width: 1px;
        }}
        .sf-block .sf-tbl-h:not(.sortable) {{
            color: var(--meryu-line);
            box-shadow: inset 0 -1px 0 rgb(from var(--meryu-line) r g b/40%);
        }}
        .sf-block .sf-tbl-row.last:not(.sel) > .sf-tbl-c {{
            box-shadow: inset 0 1px 0 var(--l2);
        }}
        .sf-block-opt.on:not(:focus-visible, :active) {{
            color: var(--meryu-line);
            background: var(--meryu-paper);
        }}
        .tv-pb.past .tv-pb-rule {{
            background: linear-gradient(90deg, rgb(from var(--meryu-line) r g b/48%), transparent 75%);
        }}
        .tv-pb:not(.past) .k-dir .s-anchor {{ color: var(--meryu-line); }}
        .tv-pb.past :is(.s-path, .s-branch) {{ color: var(--t3); }}
    }}

    #tn-ps :is(.ps-file, .ps-hit).on:not(:active) {{
        background-image: linear-gradient(90deg, var(--meryu-optic) 3px, transparent 3px);
    }}

    /* 行标：只在读到的位置着色，不为工具栏增加底板。 */
    html:not(.tn-phone) .tn-pane.file .ed:has(> .ed-body > .ed-code:not(.ed-hex)) {{
        > .ed-bar {{
            .ed-loc-name:not(:hover, :focus-visible, .open) {{ color: var(--meryu-line); }}
            .ed-key.cur:not(:hover, :focus-visible, .open) {{
                box-shadow: inset 0 -1px 0 var(--meryu-optic-ink);
                border-radius: 0;
            }}
        }}
        > .ed-body > .ed-code {{
            --ed-num: rgb(from var(--ed-fg) r g b/48%);
            --ed-num-cur: var(--meryu-line);
            --ed-line: rgb(from var(--meryu-optic) r g b/6%);
            --ed-caret: var(--meryu-line);
            --ed-mark: rgb(from var(--meryu-line) r g b/19%);
            --ed-hit: rgb(from var(--meryu-optic) r g b/31%);
            --ed-sticky-line: rgb(from var(--meryu-line) r g b/22%);
            .ed-find {{
                border-radius: 6px;
                box-shadow: inset 0 -2px 0 var(--meryu-line), 0 3px 12px rgb(from var(--meryu-shadow-tint) r g b/20%);
            }}
            .ed-find-count:not(.none) {{ color: var(--meryu-line); }}
        }}
    }}

    /* 差异视图的同一段文字可以同时带有行内改动和查找标记，命中优先。 */
    #tn-ps .ps-mark,
    .gb-surface .kd-t .fh {{
        color: var(--t1);
        background-color: rgb(from var(--warn) r g b/17%);
        box-shadow: inset 0 0 0 1px rgb(from var(--warn) r g b/45%);
    }}

    #tn-ps .ps-hit.on .ps-mark,
    .gb-surface .kd-r.cur .kd-t .fh {{
        color: var(--t1);
        background-color: rgb(from var(--meryu-optic) r g b/24%);
        box-shadow: inset 0 0 0 1px var(--meryu-optic);
    }}

    #tn-ps .ps-del {{
        background-color: rgb(from var(--bad) r g b/13%);
        text-decoration: line-through;
    }}

    #tn-ps .ps-ins {{
        background-color: rgb(from var(--ok) r g b/16%);
        box-shadow: inset 0 -1px 0 var(--ok);
    }}

    /* 合镜：统一行和分栏半行共用色阶，行号承载增删，词内变化仍由宿主标出。 */
    .gb-surface :is(.kd-r, .kd-h).add {{
        --meryu-change: var(--omp-success);
        --ok-tint: rgb(from var(--meryu-change) r g b/3%);
        --ok-tint-strong: rgb(from var(--ok) r g b/20%);
    }}

    .gb-surface :is(.kd-r, .kd-h).del {{
        --meryu-change: var(--omp-error);
        --bad-tint: rgb(from var(--meryu-change) r g b/3%);
        --bad-tint-strong: rgb(from var(--bad) r g b/17%);
    }}

    .gb-surface .kd-r:not(.pk, .kc) .kd-h:is(.add, .del) .kd-g:not(:hover),
    .gb-surface .kd-r:is(.add, .del):not(.pk, .kc) .kd-g:not(:hover) {{
        background: rgb(from var(--meryu-change) r g b/16%);
    }}

    .gb-surface .kd-t :is(.tk-doc, .tk-comment):not(.fh) {{
        color: var(--t2);
    }}

    .gb-surface .kd-t .mk:is(.tk-doc, .tk-comment):not(.fh) {{
        color: var(--t1);
    }}

    .gb-surface .kd-head {{
        background: linear-gradient(90deg, var(--meryu-line), var(--meryu-optic)) no-repeat left bottom / 100% 1px,
            linear-gradient(110deg, var(--meryu-card), var(--meryu-paper));
    }}

    .gb-surface .kd-r.hk {{
        --meryu-rail: var(--meryu-optic-ink);
        background: linear-gradient(90deg, rgb(from var(--meryu-rail) r g b/13%), transparent 80%), var(--meryu-card);
        box-shadow: inset 3px 0 0 var(--meryu-rail);
    }}

    .gb-surface .kd-r.hk.cur {{
        --meryu-rail: var(--meryu-line);
        background: linear-gradient(90deg, rgb(from var(--meryu-rail) r g b/26%), transparent 84%), var(--meryu-card);
        box-shadow: inset 4px 0 0 var(--meryu-rail), inset 0 1px 0 rgb(from var(--meryu-rail) r g b/45%);
    }}

    .gb-surface .kd-r.hk .kd-hh {{
        color: var(--meryu-rail);
    }}

    .gb-surface .kd-r.hk.cur .kd-hh {{
        font-weight: 700;
    }}

    .gb-surface .kd-r.pk:not(.sp), .gb-surface .kd-r.pk .kd-h:not(.none) {{
        background: rgb(from var(--meryu-line) r g b/16%);
        box-shadow: inset 4px 0 0 var(--meryu-line);
    }}

    .gb-surface .kd-bar {{
        background: var(--meryu-card);
        box-shadow: inset 0 0 0 1px var(--meryu-line), 0 4px 22px rgb(0 0 0/27%);
        border-radius: 8px;
    }}

    .gb-surface .kd-bar-n {{
        color: var(--meryu-line);
        font-weight: 650;
    }}

    .gb-surface .kd-bar .btn.tint:not(.bad, :disabled, :hover, :active),
    .gb-surface .kd-r.hk.cur .kd-hb:not(.bad, :disabled, :hover, :active) {{
        background: var(--meryu-optic);
        color: var(--meryu-paper);
    }}

    /* 工作树与文件面板共用虚拟列表。仅在 Git 块中装饰分组，不改行高。 */
    .gb .gb-inspector > .ki-wip {{
        background: var(--tn-bg-2);
    }}

    .gb .ki-wip .ki-head {{
        background: var(--meryu-card);
        box-shadow: inset 0 -1px 0 var(--omp-border);
    }}

    .gb .ki-wip .ki-group {{
        --meryu-section: var(--meryu-line);
        margin: 12px 8px 0;
        padding: 8px;
        background: var(--meryu-card);
        border-radius: 10px 10px 0 0;
        box-shadow: inset 0 2px 0 var(--meryu-section);
    }}

    .gb .ki-wip .ki-group.staged {{
        --meryu-section: var(--meryu-optic-ink);
    }}

    .gb .ki-wip .ki-gtitle {{
        color: var(--meryu-section);
        font-weight: 650;
    }}

    .gb .ki-wip .ki-group .ki-fn {{
        background: rgb(from var(--meryu-section) r g b/14%);
        color: var(--meryu-section);
        border-radius: 10px;
    }}

    .gb .ki-wip .ki-list {{
        margin: 0 8px;
        background: var(--meryu-card);
        border-radius: 0 0 10px 10px;
    }}

    .gb .ki-wip .ki-file.on:not(:focus-visible, :active) {{
        background: rgb(from var(--meryu-optic) r g b/14%);
        box-shadow: inset 0 0 0 1px rgb(from var(--meryu-optic) r g b/40%);
    }}

    .gb .ki-wip .ki-composer {{
        margin: 8px;
        background: var(--meryu-card);
        border-radius: 10px;
        box-shadow: inset 0 0 0 1px var(--omp-border);
    }}

    /* 编年表头与分支轨道。连线由宿主绘制，标签和节点沿用同一条轨道的 --lc。 */
    .gb .kg-head {{
        background: var(--meryu-scale) no-repeat left top / 245px 6px, var(--meryu-card);
        box-shadow: inset 0 -1px 0 var(--meryu-line);
    }}

    .gb .kg-h {{
        color: var(--meryu-line);
        font-weight: 650;
    }}

    .gb .kg-row :is(.kg-sha, .kg-date), .gb .ki-meta .v.sha {{
        font-family: var(--mono);
        font-size: 11px;
        color: var(--t2);
    }}

    .gb .kg-row.local .kg-sha, .gb .ki-local {{
        color: var(--meryu-line);
    }}

    .gb .kg-row:not(.sel, .hit, :hover) .kg-refs {{
        background: linear-gradient(90deg, rgb(from var(--meryu-optic) r g b/3%), rgb(from var(--meryu-optic) r g b/8%));
    }}

    .gb .kg-row:not(.sel, .hit, :hover) .kg-lanes {{
        background: rgb(from var(--meryu-optic) r g b/8%);
        box-shadow: inset -1px 0 0 rgb(from var(--meryu-optic) r g b/25%);
    }}

    .gb .kg-chip {{ border-radius: 12px; }}

    .gb .kg-chip.br:not(.head, :hover) {{
        background: rgb(from var(--lc) r g b/16%);
        box-shadow: inset 0 0 0 1px var(--lc);
    }}

    .gb .kg-link {{
        background: linear-gradient(90deg, rgb(from var(--lc) r g b/28%), var(--lc));
    }}

    .gb .kg-row.sel .kg-subj {{
        color: var(--meryu-optic-ink);
        font-weight: 650;
    }}

    .gb .kg-row.hit:not(.sel) .kg-subj {{ color: var(--meryu-line); }}

    .gb .kg-row.sel .kg-av {{
        box-shadow: 0 0 0 2px var(--lc), 0 0 0 5px rgb(from var(--lc) r g b/22%);
    }}

    /* 提交卷宗和范围摘要共用右栏，工作树的暂存卡保持独立。 */
    .gb .gb-inspector > .ki:not(.ki-wip) {{ background: var(--tn-bg-2); }}

    .gb .ki:not(.ki-wip) .ki-head {{
        background: var(--meryu-scale) no-repeat center top / 75% 7px, var(--meryu-card);
        box-shadow: inset 0 -1px 0 var(--meryu-line);
    }}

    .gb .ki:not(.ki-wip) :is(.ki-eyebrow, .ki-ftitle) {{ color: var(--meryu-line); }}

    .gb .ki:not(.ki-wip) .ki-msg {{
        margin: 10px 9px 0;
        padding: 14px;
        background: var(--meryu-prism-chart) no-repeat right top / 175px 116px,
            linear-gradient(115deg, rgb(from var(--meryu-line) r g b/12%), transparent), var(--meryu-card);
        border-radius: 10px;
        box-shadow: inset 0 0 0 1px rgb(from var(--meryu-line) r g b/42%);
    }}

    .gb .ki-msg .ki-subject {{
        font: 600 21px/1.3 Georgia, serif;
        color: var(--meryu-line);
    }}

    .gb .ki-range-meta, .gb .ki-commits .h {{ color: var(--meryu-optic-ink); }}

    .gb .ki:not(.ki-wip) :is(.ki-people, .ki-fsec) {{
        margin: 9px 9px 0;
        border-radius: 10px 10px 0 0;
        background: var(--meryu-card);
    }}

    .gb .ki:not(.ki-wip) .ki-fsec {{ box-shadow: inset 0 2px 0 var(--meryu-optic-ink); }}

    .gb .ki:not(.ki-wip) :is(.ki-meta, .ki-list) {{
        margin: 0 9px;
        border-radius: 0 0 10px 10px;
        background: var(--meryu-card);
    }}

    /* 菜单的键盘和指针共用 sel，子菜单驻留、提交闪烁与危险项交给宿主。 */
    .pop[role='menu'] .mi.sel:not(.open, .chosen, .danger, .dis, :active) {{
        background-image: linear-gradient(100deg, rgb(from var(--meryu-optic) r g b/12%),
            rgb(from var(--meryu-optic) r g b/3%));
        color: var(--meryu-optic-ink);
    }}

    .pop[role='menu'] .mi.sel:not(.open, .chosen, .danger, .dis, :active)::part(keys) {{
        color: var(--meryu-line-cool);
    }}

    .pf.sheet .pf-groups.plated > .pf-plate,
    .pf.sheet .pf-seg.mode-seg:not(:active) > .mthumb {{
        background-image: linear-gradient(105deg, rgb(from var(--meryu-optic) r g b/14%),
            rgb(from var(--meryu-optic) r g b/5%));
    }}

    .pf.sheet .pf-seg.mode-seg > button.on:not(:disabled, [aria-disabled='true']) {{
        color: var(--meryu-optic-ink);
    }}

    .pf.sheet .pf-sec-t {{
        background: radial-gradient(circle, var(--meryu-line) 2px, transparent 3px) no-repeat left center / 10px 10px;
    }}

    .tn-ib-badge.on {{
        color: var(--meryu-optic-ink);
        background-color: rgb(from var(--meryu-optic) r g b/14%);
    }}

    .tn-ib-badge .tn-ib-pip {{
        background-color: var(--meryu-line);
        color: var(--meryu-paper);
    }}

    .tn-cmdk .tn-pl-empty-ic,
    .kg-empty .kg-empty-mark,
    .tn-ib .tn-ib-empty::part(icon) {{
        background-image: var(--meryu-empty-dial);
        background-position: center;
        background-size: contain;
        background-repeat: no-repeat;
    }}

    .tn-cmdk .tn-pl-empty-ic,
    .kg-empty .kg-empty-mark {{
        color: var(--meryu-optic-ink);
    }}
}}

@media (prefers-contrast: more) {{
    :root {{
        --tv-m1: rgb(from var(--warn) r g b/32%);
        --tv-m2: rgb(from var(--meryu-optic) r g b/42%);
    }}

    #tn-ps .ps-list,
    .tn-stage > .pf.sheet .pf-scroll {{
        mask-image: none;
    }}

    #tn-ps .ps-hit.on .ps-mark,
    .gb-surface .kd-r.cur .kd-t .fh {{
        background-color: var(--meryu-optic-ink);
        color: var(--meryu-paper);
        box-shadow: inset 0 0 0 1px var(--t1);
    }}

    #tn-ps .ps-ins,
    .gb-surface .kd-t .mk:not(.fh) {{
        text-decoration: underline;
    }}
}}'''
