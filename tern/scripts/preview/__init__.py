"""预览版各区域共用一张样式表，运行时只继承随包的基础配色。"""
from pathlib import Path
from urllib.parse import quote


def image(svg: str) -> str:
    return 'url("data:image/svg+xml,' + quote(svg, safe="/:,=") + '")'


def render(mode: str, colors: dict) -> str:
    from . import desk, icons, shell

    layers = [shell.render(mode, colors), icons.render(mode, colors), desk.render(mode, colors)]
    # 工作态的月汐覆盖开场笺台；浮层最后绘制。
    for section in ("astral", "reader", "reader-dock", "sidebar", "panes", "popovers", "mail"):
        filename = f"{section}.css" if section in ("reader-dock", "sidebar") else f"{section}-{mode}.css"
        layers.append(Path(__file__).with_name(filename).read_text(encoding="utf-8"))
    return "\n".join(layers)
